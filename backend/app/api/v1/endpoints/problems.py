import uuid
import re
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user, get_current_active_superuser
from app.models.user import User
from app.models.problem import Problem
from app.models.topic import Topic
from app.schemas.problem import (
    ProblemCreate,
    ProblemUpdate,
    ProblemResponse,
    DatasetUploadRequest
)

router = APIRouter()

def slugify(text: str) -> str:
    return re.sub(r'[\W_]+', '-', text.lower()).strip('-')

@router.get("", response_model=List[ProblemResponse])
async def list_problems(
    difficulty: Optional[str] = None,
    topic_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve list of problems with optional filtering"""
    query = select(Problem).options(selectinload(Problem.topics))
    if difficulty:
        query = query.where(Problem.difficulty == difficulty)
    
    result = await db.execute(query)
    problems = result.scalars().all()
    
    # Simple in-memory filter for topics if specified
    if topic_id:
        problems = [p for p in problems if any(t.id == topic_id for t in p.topics)]
        
    return problems

@router.get("/{problem_id}", response_model=ProblemResponse)
async def get_problem(
    problem_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve problem details by ID"""
    result = await db.execute(
        select(Problem).options(selectinload(Problem.topics)).where(Problem.id == problem_id)
    )
    problem = result.scalars().first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem

@router.post("", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
async def create_problem(
    problem_in: ProblemCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_active_superuser)
):
    """Create a new problem (Admin only)"""
    slug = slugify(problem_in.title)
    
    # Check if slug exists
    result = await db.execute(select(Problem).where(Problem.slug == slug))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Problem with this title/slug already exists")
    
    db_problem = Problem(
        title=problem_in.title,
        slug=slug,
        difficulty=problem_in.difficulty,
        statement=problem_in.statement,
        constraints=problem_in.constraints,
        examples=problem_in.examples,
        hidden_test_cases=problem_in.hidden_test_cases,
        solution_template=problem_in.solution_template
    )
    
    topics_to_add = []
    if problem_in.topic_ids:
        topic_result = await db.execute(select(Topic).where(Topic.id.in_(problem_in.topic_ids)))
        topics_to_add.extend(topic_result.scalars().all())
        
    if problem_in.topic_names:
        for t_name in problem_in.topic_names:
            t_slug = slugify(t_name)
            t_res = await db.execute(select(Topic).where(Topic.slug == t_slug))
            t_obj = t_res.scalars().first()
            if not t_obj:
                t_obj = Topic(name=t_name, slug=t_slug)
                db.add(t_obj)
                await db.flush() # ensure it has an ID before committing
            if t_obj not in topics_to_add:
                topics_to_add.append(t_obj)
                
    if topics_to_add:
        db_problem.topics = topics_to_add

    db.add(db_problem)
    await db.commit()
    await db.refresh(db_problem)
    
    return db_problem

@router.put("/{problem_id}", response_model=ProblemResponse)
async def update_problem(
    problem_id: uuid.UUID,
    problem_in: ProblemUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_active_superuser)
):
    """Update an existing problem (Admin only)"""
    result = await db.execute(select(Problem).options(selectinload(Problem.topics)).where(Problem.id == problem_id))
    db_problem = result.scalars().first()
    if not db_problem:
        raise HTTPException(status_code=404, detail="Problem not found")
        
    update_data = problem_in.dict(exclude_unset=True)
    
    if "topic_ids" in update_data:
        topic_ids = update_data.pop("topic_ids")
        if topic_ids:
            topic_result = await db.execute(select(Topic).where(Topic.id.in_(topic_ids)))
            topics = topic_result.scalars().all()
            db_problem.topics = topics
        else:
            db_problem.topics = []
            
    if "title" in update_data and update_data["title"]:
        db_problem.slug = slugify(update_data["title"])
        
    for field, value in update_data.items():
        setattr(db_problem, field, value)
        
    db.add(db_problem)
    await db.commit()
    await db.refresh(db_problem)
    return db_problem

@router.delete("/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_problem(
    problem_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_active_superuser)
):
    """Delete a problem (Admin only)"""
    result = await db.execute(select(Problem).where(Problem.id == problem_id))
    db_problem = result.scalars().first()
    if not db_problem:
        raise HTTPException(status_code=404, detail="Problem not found")
        
    await db.delete(db_problem)
    await db.commit()
    return None

@router.post("/dataset", status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    dataset_in: DatasetUploadRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_active_superuser)
):
    """Upload multiple problems as a dataset (Admin only)"""
    created = 0
    for prob in dataset_in.problems:
        slug = slugify(prob.title)
        
        # Check if slug exists
        res = await db.execute(select(Problem).where(Problem.slug == slug))
        if res.scalars().first():
            continue # Skip existing
            
        db_problem = Problem(
            title=prob.title,
            slug=slug,
            difficulty=prob.difficulty,
            statement=prob.statement,
            constraints=prob.constraints,
            examples=prob.examples,
            hidden_test_cases=prob.hidden_test_cases,
            solution_template=prob.solution_template
        )
        
        topics_to_add = []
        if prob.topic_ids:
            topic_res = await db.execute(select(Topic).where(Topic.id.in_(prob.topic_ids)))
            topics_to_add.extend(topic_res.scalars().all())
            
        if prob.topic_names:
            for t_name in prob.topic_names:
                t_slug = slugify(t_name)
                t_res = await db.execute(select(Topic).where(Topic.slug == t_slug))
                t_obj = t_res.scalars().first()
                if not t_obj:
                    t_obj = Topic(name=t_name, slug=t_slug)
                    db.add(t_obj)
                    await db.flush()
                if t_obj not in topics_to_add:
                    topics_to_add.append(t_obj)
                    
        if topics_to_add:
            db_problem.topics = topics_to_add
            
        db.add(db_problem)
        created += 1
        
    await db.commit()
    return {"message": f"Dataset processed. Created {created} new problems."}
