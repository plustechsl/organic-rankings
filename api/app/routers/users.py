from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import REFERRAL_TO_AURA
from app.db.database import get_db
from app.routers.lists import serialize_list
from app.models.link import Link
from app.models.list import LinkList
from app.models.referral import Invitation
from app.models.user import User
from app.services.translations import ensure_translations, get_lang


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


def get_referral_points(user_id: int, db: Session) -> int:
    points = db.scalar(
        select(func.coalesce(func.sum(Invitation.points), 0)).where(
            Invitation.inviter_id == user_id,
            Invitation.status == "approved",
        )
    )

    return int(points or 0)


def get_user_aura(user: User, db: Session) -> int:
    if user.role == "admin":
        return 0

    aura = db.scalar(
        select(func.coalesce(func.sum(Link.points), 0))
        .where(Link.user_id == user.id)
    )

    total = int(aura or 0)

    if REFERRAL_TO_AURA:
        total += get_referral_points(user.id, db)

    return total


@router.get("")
def list_users(
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(
            User,
            func.coalesce(func.sum(Link.points), 0).label("aura"),
        )
        .outerjoin(Link, Link.user_id == User.id)
        .where(
            User.is_active.is_(True),
            User.role != "admin",
        )
        .group_by(User.id)
    ).all()

    referral_points = {}

    if REFERRAL_TO_AURA:
        referral_points = {
            inviter_id: int(points or 0)
            for inviter_id, points in db.execute(
                select(
                    Invitation.inviter_id,
                    func.coalesce(func.sum(Invitation.points), 0),
                )
                .where(Invitation.status == "approved")
                .group_by(Invitation.inviter_id)
            ).all()
        }

    users = [
        {
            "id": user.id,
            "username": user.username,
            "created_at": user.created_at,
            "aura": int(aura or 0) + referral_points.get(user.id, 0),
        }
        for user, aura in rows
    ]

    users.sort(
        key=lambda item: (-item["aura"], item["username"]),
    )

    return users


@router.get("/{user_id}")
def get_user(
    user_id: int,
    lang: str | None = Depends(get_lang),
    db: Session = Depends(get_db),
):
    user = db.scalar(
        select(User).where(User.id == user_id)
    )

    if not user or not user.is_active:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    lists = db.scalars(
        select(LinkList)
        .options(joinedload(LinkList.user), selectinload(LinkList.links))
        .where(LinkList.user_id == user_id)
    ).all()

    lists = sorted(
        lists,
        key=lambda link_list: (
            sum(link.points for link in link_list.links),
            link_list.created_at,
        ),
        reverse=True,
    )

    translations = {}

    if lang:
        translations = ensure_translations(
            db,
            "list",
            lists,
            lang,
            get_title=lambda link_list: link_list.title,
            get_description=lambda link_list: link_list.description,
        )

    return {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "created_at": user.created_at,
        "aura": get_user_aura(user, db),
        "lists": [
            serialize_list(
                link_list,
                translation=translations.get(link_list.id),
            )
            for link_list in lists
        ],
    }
