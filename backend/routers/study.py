from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import get_current_user
from database import get_db
from models import Goal, StudySession, Subject, Task, User
from schemas import GoalCreate, GoalResponse, SessionCreate, SessionResponse

router = APIRouter(prefix="/api", tags=["Nauka, Cele i Raporty"])


@router.get("/sessions", response_model=list[SessionResponse])
async def list_sessions(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = (
        await db.execute(
            select(StudySession).where(StudySession.user_id == user.id).order_by(StudySession.started_at.desc())
        )
    ).scalars().all()
    return list(rows)


@router.post("/sessions", response_model=SessionResponse, status_code=201)
async def create_session(
    data: SessionCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = await db.get(Subject, data.subject_id)
    if not subject or subject.user_id != user.id:
        raise HTTPException(status_code=404, detail="Przedmiot nie istnieje.")

    started = data.started_at or datetime.now(timezone.utc)
    session = StudySession(
        user_id=user.id,
        subject_id=data.subject_id,
        task_id=data.task_id,
        started_at=started,
        duration_minutes=data.duration_minutes,
        notes=data.notes,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


@router.get("/goals", response_model=list[GoalResponse])
async def list_goals(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    goals = list((await db.execute(select(Goal).where(Goal.user_id == user.id))).scalars().all())
    sessions = list((await db.execute(select(StudySession).where(StudySession.user_id == user.id))).scalars().all())
    tasks = list((await db.execute(select(Task).where(Task.user_id == user.id, Task.status == "done"))).scalars().all())

    result: list[GoalResponse] = []
    for g in goals:
        mins = sum(s.duration_minutes for s in sessions if g.start_date <= s.started_at.date() <= g.end_date)
        done_cnt = sum(
            1
            for t in tasks
            if t.completed_at is not None and g.start_date <= t.completed_at.date() <= g.end_date
        )
        item = GoalResponse.model_validate(g)
        item.progress_minutes = mins
        item.progress_tasks = done_cnt
        result.append(item)
    return result


@router.post("/goals", response_model=GoalResponse, status_code=201)
async def create_goal(
    data: GoalCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    goal = Goal(user_id=user.id, **data.model_dump())
    db.add(goal)
    await db.commit()
    await db.refresh(goal)
    return GoalResponse.model_validate(goal)


@router.get("/reports/summary")
async def reports_summary(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subjects = list((await db.execute(select(Subject).where(Subject.user_id == user.id))).scalars().all())
    tasks = list((await db.execute(select(Task).where(Task.user_id == user.id))).scalars().all())
    sessions = list((await db.execute(select(StudySession).where(StudySession.user_id == user.id))).scalars().all())

    by_subject = []
    for sub in subjects:
        sub_mins = sum(s.duration_minutes for s in sessions if s.subject_id == sub.id)
        sub_done = sum(1 for t in tasks if t.subject_id == sub.id and t.status == "done")
        sub_total = sum(1 for t in tasks if t.subject_id == sub.id)
        by_subject.append(
            {
                "subject_id": sub.id,
                "subject_name": sub.name,
                "color": sub.color,
                "minutes_spent": sub_mins,
                "tasks_done": sub_done,
                "tasks_total": sub_total,
            }
        )

    total_minutes = sum(s.duration_minutes for s in sessions)
    done_tasks = sum(1 for t in tasks if t.status == "done")

    return {
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 2),
        "tasks_done": done_tasks,
        "tasks_total": len(tasks),
        "by_subject": by_subject,
    }