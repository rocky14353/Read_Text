"""
app/routers/rewards.py — Rewards and badge routes.
"""
from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import select

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.exceptions import NotFoundError
from app.models.child import Child
from app.models.reward import Reward

router = APIRouter(prefix="/api/rewards", tags=["Rewards"])


@router.get("/{child_id}")
async def get_rewards(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get all rewards/badges earned by a child."""
    await _verify_child(child_id, current_user.id, db)
    result = await db.execute(
        select(Reward)
        .where(Reward.child_id == child_id)
        .order_by(Reward.earned_at.desc())
    )
    rewards = result.scalars().all()
    return [
        {
            "id": r.id,
            "badge_type": r.badge_type,
            "badge_name": r.badge_name,
            "badge_emoji": r.badge_emoji,
            "description": r.description,
            "xp_value": r.xp_value,
            "is_claimed": r.is_claimed,
            "earned_at": r.earned_at.isoformat(),
        }
        for r in rewards
    ]


@router.post("/claim/{reward_id}")
async def claim_reward(reward_id: str, current_user: CurrentUserDep, db: DBDep):
    """Mark a reward as claimed (viewed/acknowledged by child)."""
    result = await db.execute(select(Reward).where(Reward.id == reward_id))
    reward = result.scalar_one_or_none()
    if not reward:
        raise NotFoundError("Reward")

    reward.is_claimed = True
    reward.claimed_at = datetime.now()
    await db.flush()
    return {"message": "Reward claimed!", "badge": reward.badge_name}


async def _verify_child(child_id: str, parent_id: str, db):
    result = await db.execute(
        select(Child).where(Child.id == child_id, Child.parent_id == parent_id)
    )
    if not result.scalar_one_or_none():
        raise NotFoundError("Child profile")
