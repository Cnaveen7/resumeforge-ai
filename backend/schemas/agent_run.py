from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class AgentRunBase(BaseModel):
    agent_name: str
    status: str
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    execution_time_ms: Optional[int] = None
    error_message: Optional[str] = None

class AgentRunOut(AgentRunBase):
    id: str
    user_id: str
    created_at: datetime

    class Config:
        from_attributes = True
