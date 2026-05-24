from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.problem import Problem
from app.schemas.hint import HintRequest, HintResponse

router = APIRouter()

@router.post("/generate", response_model=HintResponse)
async def generate_mentor_hint(
    request: HintRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    MODULE_12_AI_HINT_SYSTEM
    Intelligent Coding Assistant endpoint acting as a mentor.
    Provides structured guidance without giving away the direct answer.
    """
    # Fetch problem details to ground the AI response
    res = await db.execute(
        select(Problem).options(selectinload(Problem.topics))
        .where(Problem.id == request.problem_id)
    )
    problem = res.scalars().first()
    
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    code = request.source_code.lower()
    topic_names = [t.name for t in problem.topics]
    
    # -----------------------------------------------------------------
    # MOCK AI MENTOR LOGIC (In production, replace with LLM Agent call)
    # -----------------------------------------------------------------
    
    # Base restriction rule validation
    restriction_notice = "Remember, I won't write the code for you, but I'll guide you there. "
    
    response_msg = ""
    
    if request.hint_type == "step":
        if not code.strip() or code.strip() == problem.solution_template.strip().lower():
            response_msg = "It looks like you're just starting. Begin by defining your edge cases. What happens if the input is empty or null?"
        elif "for" not in code and "while" not in code:
            response_msg = restriction_notice + "You haven't added any loops yet. Think about how you need to traverse the data structure."
        elif "return" not in code:
            response_msg = "You have some logic laid out, but don't forget to return the final accumulated result or index."
        else:
            response_msg = restriction_notice + "You have the basic structure. Have you trace-tested your logic against the primary example test case?"

    elif request.hint_type == "pattern":
        if "Dynamic Programming" in topic_names or "dp" in problem.title.lower():
            response_msg = restriction_notice + "This problem has overlapping subproblems. Can you identify the recurrence relation? Try thinking about what state you need to cache."
        elif "Two Pointers" in topic_names or "Sliding Window" in topic_names:
            response_msg = restriction_notice + "Notice how we need to find a contiguous subarray or pair? A two-pointer approach or a sliding window moving from left to right would be optimal here."
        elif "Graphs" in topic_names or "Trees" in topic_names:
            response_msg = "You need to traverse connected nodes. Consider whether a Breadth-First Search (queue) or Depth-First Search (stack/recursion) is more appropriate for finding this specific path."
        else:
            if topic_names:
                response_msg = f"Consider patterns related to {', '.join(topic_names)}. Can you map this to a known algorithm in those domains?"
            else:
                response_msg = "Try to break this down. Does it require sorting first, or can you process it in a single linear pass using a hash map?"

    elif request.hint_type == "optimization":
        if "for" in code and ("for" in code[code.find("for")+3:]) and "O(N)" in problem.constraints:
            response_msg = "I see nested loops, which usually indicates O(N^2) time complexity. Can you use a Hash Map or a Set to reduce the inner loop lookup to O(1)?"
        elif "sort(" in code:
            response_msg = "Sorting takes O(N log N). Is it absolutely necessary to sort, or could you keep a running maximum/minimum in a single O(N) pass?"
        else:
            response_msg = "Your current approach looks structurally sound. To optimize space, see if you can modify the input array in-place instead of allocating new memory."

    elif request.hint_type == "complexity":
        response_msg = restriction_notice + "Based on your current code structure: "
        if "for" in code and ("for" in code[code.find("for")+3:]):
            response_msg += "Your time complexity is likely O(N^2) due to nested loops. Space complexity looks to be O(1) or O(N) depending on your allocations."
        else:
            response_msg += "Your time complexity appears to be O(N) since you are doing linear passes. "
            if "[]" in code or "{}" in code or "set(" in code or "dict(" in code:
                response_msg += "Your space complexity is O(N) because you are storing elements in an auxiliary data structure."
            else:
                response_msg += "Your space complexity seems to be O(1) as you are only using primitive variables."
    else:
        response_msg = "I'm here to help! What kind of guidance do you need: next steps, patterns, optimization, or complexity analysis?"

    return HintResponse(
        hint_type=request.hint_type,
        message=response_msg
    )
