from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.deps import get_db
from app.models.category import Category
from app.models.course import Course
from app.schemas.course import CourseCreate, CourseOut, CourseUpdate

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=list[CourseOut])
def list_courses(
    categoria: int | None = Query(default=None),
    fecha_inicio: date | None = Query(default=None),
    fecha_fin: date | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Course]:
    q = db.query(Course)

    if categoria is not None:
        q = q.filter(Course.category_id == categoria)

    if fecha_inicio is not None:
        q = q.filter(Course.start_date >= fecha_inicio)

    if fecha_fin is not None:
        q = q.filter(Course.end_date <= fecha_fin)

    return q.order_by(Course.id.desc()).all()


@router.post("", response_model=CourseOut, status_code=201, dependencies=[Depends(get_current_user)])
def create_course(payload: CourseCreate, db: Session = Depends(get_db)) -> Course:
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=422, detail="end_date must be >= start_date")

    cat = db.query(Category).filter(Category.id == payload.category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    course = Course(**payload.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.put("/{id}", response_model=CourseOut, dependencies=[Depends(get_current_user)])
def update_course(id: int, payload: CourseUpdate, db: Session = Depends(get_db)) -> Course:
    course = db.query(Course).filter(Course.id == id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    data = payload.model_dump(exclude_unset=True)
    if "start_date" in data or "end_date" in data:
        start = data.get("start_date", course.start_date)
        end = data.get("end_date", course.end_date)
        if end < start:
            raise HTTPException(status_code=422, detail="end_date must be >= start_date")

    if "category_id" in data:
        cat = db.query(Category).filter(Category.id == data["category_id"]).first()
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found")

    for k, v in data.items():
        setattr(course, k, v)

    db.commit()
    db.refresh(course)
    return course


@router.delete("/{id}", status_code=204, dependencies=[Depends(get_current_user)])
def delete_course(id: int, db: Session = Depends(get_db)) -> None:
    course = db.query(Course).filter(Course.id == id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    db.delete(course)
    db.commit()
    return None

