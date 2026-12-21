from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import get_current_user
from database import get_db
from models import Subject, Task, User
from schemas import TaskCreate, TaskResponse, TaskSummaryResponse, TaskUpdate

router = APIRouter(prefix="/api/tasks", tags=["Zadania"])


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    q: str | None = Query(default=None, description="Szukaj po tytule lub opisie"),
    subject_id: int | None = None,
    status_filter: Literal["todo", "in_progress", "done"] | None = Query(default=None, alias="status"),
    due_before: datetime | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(Task).where(Task.user_id == user.id)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where((Task.title.ilike(pattern)) | (Task.description.ilike(pattern)))
    if subject_id is not None:
        stmt = stmt.where(Task.subject_id == subject_id)
    if status_filter is not None:
        stmt = stmt.where(Task.status == status_filter)
    if due_before is not None:
        stmt = stmt.where(Task.due_date.is_not(None), Task.due_date <= due_before)

    rows = (await db.execute(stmt.order_by(Task.id.desc()))).scalars().all()
    return list(rows)


@router.get("/summary", response_model=TaskSummaryResponse)
async def tasks_summary(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    tasks = list((await db.execute(select(Task).where(Task.user_id == user.id))).scalars().all())
    now = datetime.now(timezone.utc)
    completed = sum(1 for t in tasks if t.status == "done")
    pending = sum(1 for t in tasks if t.status != "done")
    overdue = 0
    for t in tasks:
        if t.status != "done" and t.due_date is not None:
            due = t.due_date if t.due_date.tzinfo else t.due_date.replace(tzinfo=timezone.utc)
            if due < now:
                overdue += 1
    return TaskSummaryResponse(
        completed=completed,
        pending=pending,
        overdue=overdue,
        total=len(tasks),
    )


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(
    data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = await db.get(Subject, data.subject_id)
    if not subject or subject.user_id != user.id:
        raise HTTPException(status_code=404, detail="Wybrany przedmiot nie istnieje.")

    completed_at = datetime.now(timezone.utc) if data.status == "done" else None
    task = Task(user_id=user.id, completed_at=completed_at, **data.model_dump())
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = await db.get(Task, task_id)
    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Zadanie nie istnieje.")

    updates = data.model_dump(exclude_unset=True)
    if "subject_id" in updates:
        subject = await db.get(Subject, updates["subject_id"])
        if not subject or subject.user_id != user.id:
            raise HTTPException(status_code=404, detail="Wybrany przedmiot nie istnieje.")

    if "status" in updates:
        if updates["status"] == "done" and task.completed_at is None:
            task.completed_at = datetime.now(timezone.utc)
        elif updates["status"] != "done":
            task.completed_at = None

    for k, v in updates.items():
        setattr(task, k, v)

    await db.commit()
    await db.refresh(task)
    return task


@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = await db.get(Task, task_id)
    if not task or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Zadanie nie istnieje.")
    await db.delete(task)
    await db.commit()
    return {"message": "Usunięto zadanie."}