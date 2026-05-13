from pydantic import BaseModel, Field
from typing import Any, List, Optional


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message")


class ToolCallInfo(BaseModel):
    name: str
    args: dict[str, Any]
    result: Any


class ChatResponse(BaseModel):
    answer: str
    tool_calls: List[ToolCallInfo] = []
    error: Optional[str] = None
