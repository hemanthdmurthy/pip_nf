import uuid
from typing import Optional
from pydantic import BaseModel

class ExecuteRequest(BaseModel):
    problem_id: uuid.UUID
    language_id: int # Judge0 language ID
    source_code: str
    is_submit: bool = False # True for final submission against hidden test cases, False for "Run"

class ExecuteResponse(BaseModel):
    status: str
    stdout: Optional[str] = None
    stderr: Optional[str] = None
    compile_output: Optional[str] = None
    time: Optional[float] = None
    memory: Optional[float] = None
    message: Optional[str] = None

class SubmissionSchema(BaseModel):
    id: uuid.UUID
    problem_id: uuid.UUID
    status: str
    language: str
    runtime: Optional[float] = None
    memory: Optional[float] = None

    class Config:
        from_attributes = True
