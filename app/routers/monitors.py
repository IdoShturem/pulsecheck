from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_session
from app.models import Monitor, User
from app.schemas import MonitorCreate, MonitorRead, MonitorUpdate

router = APIRouter(prefix="/monitors", tags=["monitors"])

# The id column is a 32-bit integer; larger values make Postgres raise an error.
MonitorId = Annotated[int, Path(ge=1, le=2**31 - 1)]


def get_own_monitor(session: Session, monitor_id: int, user: User) -> Monitor:
    """Return the user's monitor, or raise 404 if they have no such monitor."""
    monitor = session.scalar(
        select(Monitor).where(
            Monitor.id == monitor_id,
            Monitor.user_id == user.id,
        )
    )
    if monitor is None:
        # Not 403 for another user's monitor: it would reveal that the id exists.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monitor not found",
        )
    return monitor


@router.post("", response_model=MonitorRead, status_code=status.HTTP_201_CREATED)
def create_monitor(
    monitor_in: MonitorCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Create a monitor for the logged-in user."""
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
    """Return all of the logged-in user's monitors."""
    return session.scalars(
        select(Monitor)
        .where(Monitor.user_id == current_user.id)
        .order_by(Monitor.id)
    ).all()


@router.get("/{monitor_id}", response_model=MonitorRead)
def get_monitor(
    monitor_id: MonitorId,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Return one of the logged-in user's monitors."""
    return get_own_monitor(session, monitor_id, current_user)


@router.patch("/{monitor_id}", response_model=MonitorRead)
def update_monitor(
    monitor_id: MonitorId,
    monitor_in: MonitorUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Update the name, the URL or both. Omitted or null fields stay the same."""
    monitor = get_own_monitor(session, monitor_id, current_user)
    if monitor_in.name is not None:
        monitor.name = monitor_in.name
    if monitor_in.url is not None:
        monitor.url = str(monitor_in.url)
    session.commit()
    session.refresh(monitor)
    return monitor


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_monitor(
    monitor_id: MonitorId,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Delete one of the logged-in user's monitors."""
    monitor = get_own_monitor(session, monitor_id, current_user)
    session.delete(monitor)
    session.commit()
