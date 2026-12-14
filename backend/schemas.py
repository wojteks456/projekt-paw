from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def _non_empty(val: str) -> str:
    cleaned = val.strip()
    if not cleaned:
        raise ValueError("Pole tekstowe nie może być puste.")
    return cleaned


class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=80)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)

    @field_validator("username")
    @classmethod
    def clean_username(cls, v: str) -> str:
        return _non_empty(v)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class SubjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    color: str = Field(default="#0d6efd", pattern=r"^#[0-9a-fA-F]{6}$")

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return _non_empty(v)


class SubjectUpdate(SubjectCreate):
    pass


class SubjectResponse(SubjectCreate):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class TaskCreate(BaseModel):
    subject_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    due_date: datetime | None = None
    priority: Literal["low", "medium", "high"] = "medium"
    status: Literal["todo", "in_progress", "done"] = "todo"
    estimated_minutes: int | None = Field(default=None, ge=1, le=2000)

    @field_validator("title")
    @classmethod
    def clean_title(cls, v: str) -> str:
        return _non_empty(v)


class TaskUpdate(BaseModel):
    subject_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    due_date: datetime | None = None
    priority: Literal["low", "medium", "high"] | None = None
    status: Literal["todo", "in_progress", "done"] | None = None
    estimated_minutes: int | None = Field(default=None, ge=1, le=2000)

    @field_validator("title")
    @classmethod
    def clean_title(cls, v: str | None) -> str | None:
        return _non_empty(v) if v is not None else None


class TaskResponse(BaseModel):
    id: int
    user_id: int
    subject_id: int
    title: str
    description: str | None
    due_date: datetime | None
    priority: str
    status: str
    estimated_minutes: int | None
    completed_at: datetime | None
    model_config = ConfigDict(from_attributes=True)


class TaskSummaryResponse(BaseModel):
    completed: int
    pending: int
    overdue: int
    total: int


class SessionCreate(BaseModel):
    subject_id: int
    task_id: int | None = None
    started_at: datetime | None = None
    duration_minutes: int = Field(..., ge=1, le=1440)
    notes: str | None = Field(default=None, max_length=300)


class SessionResponse(BaseModel):
    id: int
    user_id: int
    subject_id: int
    task_id: int | None
    started_at: datetime
    duration_minutes: int
    notes: str | None
    model_config = ConfigDict(from_attributes=True)


class GoalCreate(BaseModel):
    period_type: Literal["weekly", "monthly"]
    target_minutes: int = Field(..., ge=10, le=50000)
    target_tasks: int = Field(default=5, ge=1, le=1000)
    start_date: date
    end_date: date

    @field_validator("end_date")
    @classmethod
    def check_dates(cls, v: date, info) -> date:
        start = info.data.get("start_date")
        if start and v < start:
            raise ValueError("Data zakończenia celu nie może być wcześniejsza niż data rozpoczęcia.")
        return v


class GoalResponse(GoalCreate):
    id: int
    user_id: int
    progress_minutes: int = 0
    progress_tasks: int = 0
    model_config = ConfigDict(from_attributes=True)