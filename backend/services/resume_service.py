import os
import uuid
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from google import genai
from google.genai import types

from backend.core.config import settings
from backend.core.logger import get_logger, log_latency
from backend.models.resume import Resume
from backend.models.agent_run import AgentRun
from backend.repositories.resume import resume_repository
from backend.repositories.agent_run import agent_run_repository
from backend.agents.resume_agent import ResumeAgent
from backend.schemas.resume import ResumeProfile

# Import PDF and DOCX libraries
from pypdf import PdfReader
import docx

logger = get_logger(__name__)

class ResumeService:
    def __init__(self):
        self.agent = ResumeAgent()
        self.qdrant_client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = "resume_chunks"
        self._client = None
        self._ensure_qdrant_collection()

    @property
    def client(self):
        if self._client is None:
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY or None)
        return self._client

    def _ensure_qdrant_collection(self):
        """
        Creates the Qdrant collection if it does not already exist.
        text-embedding-004 generates 768 dimensions.
        """
        try:
            collections = self.qdrant_client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)
            if not exists:
                logger.info(f"Creating Qdrant collection: {self.collection_name}")
                self.qdrant_client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=768, distance=Distance.COSINE)
                )
        except Exception as e:
            logger.error(f"Failed to check/create Qdrant collection: {str(e)}")

    def _extract_text_from_pdf(self, file_path: str) -> str:
        text = ""
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                text += page.extract_text() or ""
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {str(e)}")
            raise ValueError(f"Failed to parse PDF file: {str(e)}")
        return text

    def _extract_text_from_docx(self, file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            text = "\n".join([p.text for p in doc.paragraphs])
        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {str(e)}")
            raise ValueError(f"Failed to parse DOCX file: {str(e)}")
        return text

    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """
        Splits text into chunks of chunk_size characters with overlapping.
        """
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunks.append(text[start:end])
            start += chunk_size - overlap
        return chunks

    async def upload_and_process_resume(
        self,
        db: Session,
        user_id: str,
        file_bytes: bytes,
        file_name: str,
        file_type: str
    ) -> Resume:
        """
        Uploads, validates, parses, structures via Gemini 3.5, chunks, embeds, and indexes the resume.
        """
        # Validate format
        normalized_type = file_type.lower()
        if normalized_type not in ["pdf", "docx"]:
            # Check extension as fallback
            ext = os.path.splitext(file_name)[1].lower().replace(".", "")
            if ext in ["pdf", "docx"]:
                normalized_type = ext
            else:
                raise ValueError("Unsupported file format. Only PDF and DOCX are allowed.")

        # Ensure upload folder exists
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        resume_id = str(uuid.uuid4())
        file_path = os.path.join(settings.UPLOAD_DIR, f"{resume_id}.{normalized_type}")

        # Save file to disk
        with open(file_path, "wb") as f:
            f.write(file_bytes)

        # 1. Parse text from file
        logger.info(f"Extracting text from uploaded file: {file_name}")
        if normalized_type == "pdf":
            raw_text = self._extract_text_from_pdf(file_path)
        else:
            raw_text = self._extract_text_from_docx(file_path)

        if not raw_text.strip():
            raise ValueError("Parsed resume file has no readable text content.")

        # 2. Run Gemini structured extraction & track agent execution metrics
        agent_run_id = str(uuid.uuid4())
        run_record = AgentRun(
            id=agent_run_id,
            user_id=user_id,
            agent_name="ResumeAgent",
            status="started",
            input_data={
                "file_name": file_name,
                "file_type": normalized_type,
                "model_name": settings.PRIMARY_MODEL
            }
        )
        db.add(run_record)
        db.commit()

        start_time = time.time()
        try:
            profile, usage_metadata, model_used = await self.agent.extract_profile(raw_text)
            execution_time_ms = int((time.time() - start_time) * 1000)
            
            # Update AgentRun details on success
            run_record.status = "completed"
            run_record.output_data = {
                "profile": profile.model_dump(),
                "usage_metadata": usage_metadata,
                "model_used": model_used
            }
            run_record.execution_time_ms = execution_time_ms
            db.commit()
            
        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            run_record.status = "failed"
            run_record.error_message = str(e)
            run_record.execution_time_ms = execution_time_ms
            db.commit()
            raise ValueError(f"AI resume parsing failed: {str(e)}")

        # 3. Create database entry
        resume_obj = Resume(
            id=resume_id,
            user_id=user_id,
            file_name=file_name,
            file_type=normalized_type,
            file_path=file_path,
            raw_text=raw_text,
            parsed_resume=profile.model_dump(),
            is_active=False
        )
        resume_repository.create(db, resume_obj)

        # 4. Generate Embeddings & save chunks to Qdrant vector database
        with log_latency(logger, "Qdrant Chunk Embedding and Indexing", {"resume_id": resume_id}):
            try:
                chunks = self._chunk_text(raw_text)
                if chunks:
                    # Request batch embeddings using the configured model with 768 output dimensions
                    response = self.client.models.embed_content(
                        model=settings.EMBEDDING_MODEL,
                        contents=chunks,
                        config=types.EmbedContentConfig(output_dimensionality=768)
                    )
                    
                    points = []
                    # In google-genai, embeddings is a list containing objects with values
                    for idx, chunk in enumerate(chunks):
                        embedding_vector = response.embeddings[idx].values
                        point_id = str(uuid.uuid4())
                        # Print dimensions for diagnostics
                        if idx == 0:
                            logger.info(f"Embeddings generated successfully: model={settings.EMBEDDING_MODEL}, dimensions={len(embedding_vector)}")
                            
                        points.append(
                            PointStruct(
                                id=point_id,
                                vector=embedding_vector,
                                payload={
                                    "user_id": user_id,
                                    "resume_id": resume_id,
                                    "chunk_id": point_id,
                                    "section": "General",
                                    "content": chunk
                                }
                            )
                        )
                    
                    # Upsert to Qdrant
                    logger.info(
                        "Initiating Qdrant vector upsert",
                        extra={
                            "collection_name": self.collection_name,
                            "points_count": len(points),
                            "vector_dimensions": len(points[0].vector) if points else 0,
                            "sample_payload": points[0].payload if points else None
                        }
                    )
                    upsert_res = self.qdrant_client.upsert(
                        collection_name=self.collection_name,
                        points=points
                    )
                    logger.info(f"Qdrant vector upsert completed successfully. Response: {upsert_res}")
            except Exception as e:
                logger.exception(f"Qdrant indexing failed for resume {resume_id}: {str(e)}")
                raise ValueError(f"Qdrant indexing failed: {str(e)}")

        # If this is the only resume for the user, set it active
        user_resumes = resume_repository.get_by_user(db, user_id)
        if len(user_resumes) == 1:
            resume_repository.set_active(db, user_id, resume_id)
            resume_obj.is_active = True

        return resume_obj

resume_service = ResumeService()
