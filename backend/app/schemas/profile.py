import uuid
from typing import Optional
from pydantic import BaseModel, ConfigDict

# Shared properties
class StudentProfileBase(BaseModel):
    skill_level: Optional[str] = "Beginner"
    prep_goal: Optional[str] = "FAANG Interview Prep"
    weekly_hours: Optional[int] = 10
    preferred_companies: Optional[str] = "Google,Meta,Amazon"

# Properties to receive on profile creation
class StudentProfileCreate(StudentProfileBase):
    pass

# Properties to receive on profile update
class StudentProfileUpdate(BaseModel):
    skill_level: Optional[str] = None
    prep_goal: Optional[str] = None
    weekly_hours: Optional[int] = None
    preferred_companies: Optional[str] = None

# Properties to return via API
class StudentProfileResponse(StudentProfileBase):
    id: uuid.UUID
    user_id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)
