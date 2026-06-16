"""
app/routers/dashboard.py — Analytics + reporting routes.
"""
from fastapi import APIRouter
from sqlalchemy import select

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.exceptions import NotFoundError
from app.models.child import Child
from app.services.analytics_service import get_child_analytics

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/{child_id}")
async def get_dashboard(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get full analytics dashboard for a child (last 30 days)."""
    child = await _get_owned_child(child_id, current_user.id, db)
    return await get_child_analytics(child, db, days=30)


@router.get("/{child_id}/weekly")
async def get_weekly_report(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get 7-day analytics report."""
    child = await _get_owned_child(child_id, current_user.id, db)
    return await get_child_analytics(child, db, days=7)


@router.get("/{child_id}/monthly")
async def get_monthly_report(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get 30-day analytics report."""
    child = await _get_owned_child(child_id, current_user.id, db)
    return await get_child_analytics(child, db, days=30)


async def _get_owned_child(child_id: str, parent_id: str, db) -> Child:
    result = await db.execute(
        select(Child).where(Child.id == child_id, Child.parent_id == parent_id)
    )
    child = result.scalar_one_or_none()
    if not child:
        raise NotFoundError("Child profile")
    return child
