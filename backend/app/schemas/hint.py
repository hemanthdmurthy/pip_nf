import uuid
from pydantic import BaseModel, Field

class HintRequest(BaseModel):
    problem_id: uuid.UUID
    source_code: str = Field(..., description="The current code written by the user")
    language: str = Field(..., description="Programming language used")
    hint_type: str = Field(..., description="Type of hint: 'step', 'pattern', 'optimization', or 'complexity'")

class HintResponse(BaseModel):
    hint_type: str
    message: str
