from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_session
from app.models import Monitor, User
from app.schemas import MonitorCreate, MonitorRead

router = APIRouter(prefix="/monitors", tags=["monitors"])


@router.post("", response_model=MonitorRead, status_code=status.HTTP_201_CREATED)
def create_monitor(
    monitor_in: MonitorCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    monitor = Monitor(
        user_id=current_user.id,
        name=monitor_in.name,
        url=str(monitor_in.url),
    )
    session.add(monitor)
    session.commit()
    session.refresh(monitor)
    return monitor


@router.get("", response_model=list[MonitorRead])
def list_monitors(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return session.scalars(
        select(Monitor)
        .where(Monitor.user_id == current_user.id)
        .order_by(Monitor.id)
    ).all()


@router.get("/{monitor_id}", response_model=MonitorRead)
def get_monitor(
    monitor_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    monitor = session.scalar(
        select(Monitor).where(
            Monitor.id == monitor_id,
            Monitor.user_id == current_user.id,
        )
    )
    if monitor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monitor not found",
        )
    return monitor
