from datetime import date, datetime

from pydantic import BaseModel, Field


class CourseBase(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    start_date: date
    end_date: date
    category_id: int


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    start_date: date | None = None
    end_date: date | None = None
    category_id: int | None = None


class CourseOut(BaseModel):
    id: int
    title: str
    description: str | None
    start_date: date
    end_date: date
    category_id: int
    created_at: datetime

    model_config = {"from_attributes": True}

