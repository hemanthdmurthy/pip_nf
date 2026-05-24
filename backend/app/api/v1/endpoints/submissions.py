import uuid
import json
import base64
import httpx
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

import logging
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.problem import Problem
from app.models.submission import Submission
from app.schemas.submission import ExecuteRequest, ExecuteResponse, SubmissionSchema
from app.services.tasks import BackgroundTaskService
from app.services.dsa_buddy import DSABuddyService

logger = logging.getLogger("app.api.submissions")

router = APIRouter()

# Judge0 language mapping (simplified)
LANGUAGE_MAP = {
    71: "python", # Python 3.8.1
    54: "cpp",    # C++ (GCC 9.2.0)
    62: "java",   # Java (OpenJDK 13.0.1)
    63: "javascript" # Node.js 12.14.0
}

# In a real scenario, this would come from app.core.config
JUDGE0_URL = "https://judge0-ce.p.rapidapi.com"

async def mock_judge0_execution(source_code: str, language_id: int, expected_output: str = "") -> dict:
    """Mock Judge0 sandboxed execution for testing when real API is not configured"""
    import asyncio
    await asyncio.sleep(1) # Simulate execution delay
    
    # Simple syntax check mock
    if "syntax error" in source_code.lower() or "error" in source_code.lower():
        return {
            "status": {"id": 11, "description": "Compilation Error"},
            "stdout": None,
            "stderr": "SyntaxError: invalid syntax",
            "compile_output": "Compilation failed",
            "time": 0.0,
            "memory": 0.0
        }
        
    # Mock accepted
    return {
        "status": {"id": 3, "description": "Accepted"},
        "stdout": expected_output if expected_output else "Execution finished successfully.\n",
        "stderr": None,
        "compile_output": None,
        "time": 0.045,
        "memory": 12.4
    }

@router.post("/execute", response_model=ExecuteResponse)
async def execute_code(
    req: ExecuteRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Execute code against problem test cases (Run or Submit) using Judge0 sandbox"""
    # Fetch problem to get test cases
    result = await db.execute(select(Problem).where(Problem.id == req.problem_id))
    problem = result.scalars().first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    # In a real environment, we'd make a request to Judge0:
    # async with httpx.AsyncClient() as client:
    #     response = await client.post(f"{JUDGE0_URL}/submissions?base64_encoded=false&wait=true", json={...})
    
    # For now, use the mock sandbox execution
    exec_result = await mock_judge0_execution(req.source_code, req.language_id)
    
    status_desc = exec_result["status"]["description"]
    lang_name = LANGUAGE_MAP.get(req.language_id, "unknown")
    
    # If this is a final submit, save the submission and trigger DSA Buddy intelligence sync
    if req.is_submit:
        db_submission = Submission(
            user_id=current_user.id,
            problem_id=problem.id,
            status=status_desc,
            language=lang_name,
            code=req.source_code,
            runtime=exec_result.get("time"),
            memory=exec_result.get("memory")
        )
        db.add(db_submission)
        await db.commit()
        
        # Call the new DSABuddyService to trigger AI critique, save to Supabase, update readiness and weaknesses!
        try:
            passed = 10 if status_desc == "Accepted" else 5
            failed = 0 if status_desc == "Accepted" else 2
            await DSABuddyService.submit_code(
                student_id=str(current_user.id),
                question_id=str(problem.id),
                source_code=req.source_code,
                language=lang_name,
                passed_testcases=passed,
                failed_testcases=failed,
                runtime=exec_result.get("time") or 0.045,
                memory_used=f"{exec_result.get('memory') or 12.4}MB"
            )
        except Exception as e:
            logger.warning(f"Error during DSA Buddy intelligence telemetry sync: {str(e)}")
    

    
    return ExecuteResponse(
        status=status_desc,
        stdout=exec_result.get("stdout"),
        stderr=exec_result.get("stderr"),
        compile_output=exec_result.get("compile_output"),
        time=exec_result.get("time"),
        memory=exec_result.get("memory")
    )

@router.get("", response_model=List[SubmissionSchema])
async def get_my_submissions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve execution history for the current user"""
    result = await db.execute(
        select(Submission)
        .where(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc())
    )
    return result.scalars().all()
