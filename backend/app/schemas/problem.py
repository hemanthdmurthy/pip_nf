import uuid
from typing import List, Optional, Any
from pydantic import BaseModel, Field

class TopicSchema(BaseModel):
    id: uuid.UUID
    name: str
    slug: str

    class Config:
        from_attributes = True

class ProblemBase(BaseModel):
    title: str
    difficulty: str
    statement: str
    constraints: Optional[str] = None
    examples: Optional[str] = None # JSON string or List[dict] depending on how it's saved. We'll use string for now.
    hidden_test_cases: Optional[str] = None
    solution_template: Optional[str] = None

class ProblemCreate(ProblemBase):
    topic_ids: Optional[List[uuid.UUID]] = []
    topic_names: Optional[List[str]] = [] # For auto-creation of topics
class ProblemUpdate(BaseModel):
    title: Optional[str] = None
    difficulty: Optional[str] = None
    statement: Optional[str] = None
    constraints: Optional[str] = None
    examples: Optional[str] = None
    hidden_test_cases: Optional[str] = None
    solution_template: Optional[str] = None
    topic_ids: Optional[List[uuid.UUID]] = None

class ProblemResponse(ProblemBase):
    id: uuid.UUID
    slug: str
    topics: List[TopicSchema] = []

    class Config:
        from_attributes = True

# Helper schemas for dataset uploads
class DatasetUploadRequest(BaseModel):
    problems: List[ProblemCreate]
