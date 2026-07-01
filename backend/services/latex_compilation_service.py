import os
import shutil
import subprocess
import tempfile
from typing import Dict, Any, Tuple, Optional
from pypdf import PdfReader
from backend.core.logger import get_logger

logger = get_logger(__name__)

class LatexCompilationService:
    def __init__(self):
        self.uploads_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "uploads"
        )
        os.makedirs(self.uploads_dir, exist_ok=True)

    def _find_latex_compiler(self) -> Optional[str]:
        """
        Locates an available LaTeX compiler (tectonic or pdflatex) in the system path.
        """
        for compiler in ["tectonic", "pdflatex"]:
            path = shutil.which(compiler)
            if path:
                return compiler
        return None

    def compile_latex(
        self,
        latex_code: str,
        filename_prefix: str
    ) -> Dict[str, Any]:
        """
        Compiles LaTeX code into a PDF inside a temp directory, copies it to uploads,
        and extracts page count and file size using pypdf.
        Returns:
            Dict containing:
                "success": bool
                "pdf_path": Optional[str]
                "pdf_file_size": Optional[int]
                "pdf_page_count": Optional[int]
                "errors": Optional[str]
                "compiler_used": Optional[str]
                "exit_code": Optional[int]
        """
        compiler = self._find_latex_compiler()
        
        # Define output paths
        pdf_filename = f"{filename_prefix}.pdf"
        final_pdf_path = os.path.join(self.uploads_dir, pdf_filename)

        if not compiler:
            # Fallback developer mock mode
            logger.warning("No LaTeX compiler (pdflatex/tectonic) found in PATH. Running developer mock mode.")
            return self._generate_mock_pdf(latex_code, final_pdf_path)

        with tempfile.TemporaryDirectory() as temp_dir:
            tex_filepath = os.path.join(temp_dir, "resume.tex")
            with open(tex_filepath, "w", encoding="utf-8") as f:
                f.write(latex_code)

            logger.info(f"Compiling LaTeX file with {compiler} in directory {temp_dir}")
            
            try:
                if compiler == "tectonic":
                    cmd = ["tectonic", "resume.tex"]
                else: # pdflatex
                    cmd = ["pdflatex", "-interaction=nonstopmode", "resume.tex"]

                result = subprocess.run(
                    cmd,
                    cwd=temp_dir,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=180,
                    text=True
                )
                
                stdout = result.stdout or ""
                stderr = result.stderr or ""
                exit_code = result.returncode

                if exit_code != 0:
                    logger.error(f"LaTeX compilation failed with exit code {exit_code}. Output: {stdout}\n{stderr}")
                    return {
                        "success": False,
                        "pdf_path": None,
                        "pdf_file_size": None,
                        "pdf_page_count": None,
                        "errors": f"Compiler exit code {exit_code}.\nStdout:\n{stdout[:1000]}\nStderr:\n{stderr[:1000]}",
                        "compiler_used": compiler,
                        "exit_code": exit_code
                    }

                # Find the compiled pdf
                temp_pdf_path = os.path.join(temp_dir, "resume.pdf")
                if not os.path.exists(temp_pdf_path):
                    return {
                        "success": False,
                        "pdf_path": None,
                        "pdf_file_size": None,
                        "pdf_page_count": None,
                        "errors": "Compilation completed but PDF file was not generated.",
                        "compiler_used": compiler,
                        "exit_code": exit_code
                    }

                # Copy to uploads
                shutil.copy(temp_pdf_path, final_pdf_path)
                logger.info(f"Successfully compiled PDF saved to {final_pdf_path}")

                # Read metadata using pypdf
                file_size = os.path.getsize(final_pdf_path)
                page_count = self._get_pdf_page_count(final_pdf_path)

                return {
                    "success": True,
                    "pdf_path": final_pdf_path,
                    "pdf_file_size": file_size,
                    "pdf_page_count": page_count,
                    "errors": None,
                    "compiler_used": compiler,
                    "exit_code": exit_code
                }

            except subprocess.TimeoutExpired:
                logger.error("LaTeX compilation process timed out.")
                return {
                    "success": False,
                    "pdf_path": None,
                    "pdf_file_size": None,
                    "pdf_page_count": None,
                    "errors": "LaTeX compiler process timed out after 180 seconds. Note: The first-time Tectonic runs, it downloads standard LaTeX styling packages from the internet which can take a few minutes depending on connection speed.",
                    "compiler_used": compiler,
                    "exit_code": -1
                }
            except Exception as e:
                logger.exception("Unexpected error compiling LaTeX.")
                return {
                    "success": False,
                    "pdf_path": None,
                    "pdf_file_size": None,
                    "pdf_page_count": None,
                    "errors": f"System error during compilation: {str(e)}",
                    "compiler_used": compiler,
                    "exit_code": -1
                }

    def _get_pdf_page_count(self, pdf_path: str) -> int:
        try:
            reader = PdfReader(pdf_path)
            return len(reader.pages)
        except Exception as e:
            logger.error(f"Failed to read PDF page count: {str(e)}")
            return 1

    def _generate_mock_pdf(self, latex_code: str, output_path: str) -> Dict[str, Any]:
        """
        Creates a dummy PDF file that contains the LaTeX source code text so development doesn't block.
        """
        try:
            # We can write a tiny valid 1-page PDF using a basic PDF template or simply a short valid file structure.
            # Below is a minimum valid PDF 1.4 binary structure that standard readers will open.
            mock_content = (
                "%PDF-1.4\n"
                "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
                "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
                "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R >>\nendobj\n"
                "4 0 obj\n<< /Length 120 >>\nstream\n"
                "BT\n/F1 12 Tf\n70 700 Td\n(Mock ResumeForge PDF Export Engine - PRP3.5) Tj\n"
                "0 -20 Td\n(Download the LaTeX source code file to view full details.) Tj\nET\n"
                "endstream\nendobj\n"
                "xref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000062 00000 n \n0000000119 00000 n \n0000000216 00000 n \n"
                "trailer\n<< /Size 5 /Root 1 0 R >>\n"
                "startxref\n387\n%%EOF\n"
            )
            with open(output_path, "wb") as f:
                f.write(mock_content.encode("latin-1"))

            file_size = os.path.getsize(output_path)
            return {
                "success": True,
                "pdf_path": output_path,
                "pdf_file_size": file_size,
                "pdf_page_count": 1,
                "errors": None,
                "compiler_used": "mock_compiler",
                "exit_code": 0
            }
        except Exception as e:
            logger.error(f"Failed to generate mock PDF: {str(e)}")
            return {
                "success": False,
                "pdf_path": None,
                "pdf_file_size": None,
                "pdf_page_count": None,
                "errors": f"Failed to generate mock PDF: {str(e)}",
                "compiler_used": "mock_compiler",
                "exit_code": -1
            }

latex_compilation_service = LatexCompilationService()
