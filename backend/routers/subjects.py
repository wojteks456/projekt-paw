from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import get_current_user
from database import get_db
from models import Subject, User
from schemas import SubjectCreate, SubjectResponse, SubjectUpdate

router = APIRouter(prefix="/api/subjects", tags=["Przedmioty"])


@router.get("", response_model=list[SubjectResponse])
async def list_subjects(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = (await db.execute(select(Subject).where(Subject.user_id == user.id))).scalars().all()
    return list(rows)


@router.post("", response_model=SubjectResponse, status_code=201)
async def create_subject(
    data: SubjectCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = Subject(user_id=user.id, name=data.name, color=data.color)
    db.add(subject)
    await db.commit()
    await db.refresh(subject)
    return subject


@router.put("/{subject_id}", response_model=SubjectResponse)
async def update_subject(
    subject_id: int,
    data: SubjectUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = await db.get(Subject, subject_id)
    if not subject or subject.user_id != user.id:
        raise HTTPException(status_code=404, detail="Przedmiot nie istnieje.")
    subject.name = data.name
    subject.color = data.color
    await db.commit()
    await db.refresh(subject)
    return subject


@router.delete("/{subject_id}")
async def delete_subject(
    subject_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = await db.get(Subject, subject_id)
    if not subject or subject.user_id != user.id:
        raise HTTPException(status_code=404, detail="Przedmiot nie istnieje.")
    await db.delete(subject)
    await db.commit()
    return {"message": "Usunięto przedmiot."}