"""
app/routers/children.py — Child profile CRUD routes.
"""
from fastapi import APIRouter
from sqlalchemy import select

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.child import Child
from app.schemas.child import ChildCreate, ChildResponse, ChildUpdate

router = APIRouter(prefix="/api/children", tags=["Children"])


@router.get("", response_model=list[ChildResponse])
async def list_children(current_user: CurrentUserDep, db: DBDep):
    """List all child profiles for the authenticated parent."""
    result = await db.execute(
        select(Child).where(Child.parent_id == current_user.id)
    )
    return result.scalars().all()


@router.post("", response_model=ChildResponse, status_code=201)
async def create_child(body: ChildCreate, current_user: CurrentUserDep, db: DBDep):
    """Create a new child profile."""
    child = Child(
        parent_id=current_user.id,
        name=body.name,
        age=body.age,
        preferred_language=body.preferred_language,
        avatar_emoji=body.avatar_emoji,
    )
    db.add(child)
    await db.flush()
    return child


@router.get("/{child_id}", response_model=ChildResponse)
async def get_child(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get a single child profile."""
    child = await _get_owned_child(child_id, current_user.id, db)
    return child


@router.put("/{child_id}", response_model=ChildResponse)
async def update_child(
    child_id: str, body: ChildUpdate, current_user: CurrentUserDep, db: DBDep
):
    """Update a child profile."""
    child = await _get_owned_child(child_id, current_user.id, db)
    if body.name is not None:
        child.name = body.name
    if body.age is not None:
        child.age = body.age
    if body.preferred_language is not None:
        child.preferred_language = body.preferred_language
    if body.avatar_emoji is not None:
        child.avatar_emoji = body.avatar_emoji
    await db.flush()
    return child


@router.delete("/{child_id}", status_code=204)
async def delete_child(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Delete a child profile and all associated data."""
    child = await _get_owned_child(child_id, current_user.id, db)
    await db.delete(child)


async def _get_owned_child(child_id: str, parent_id: str, db) -> Child:
    """Helper: fetch child and verify ownership."""
    result = await db.execute(select(Child).where(Child.id == child_id))
    child = result.scalar_one_or_none()
    if not child:
        raise NotFoundError("Child profile")
    if child.parent_id != parent_id:
        raise ForbiddenError("You don't have access to this child profile")
    return child
