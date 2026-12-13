
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Task, Dependency
from schemas import TaskCreate, TaskResponse, DependencyResponse
from dependency_service import has_cycle

app = FastAPI(title="Task Dependency API")

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Task Dependency API is running"}


@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(data: TaskCreate, db: Session = Depends(get_db)):

    task = Task(title=data.title)
    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):

    return db.query(Task).all()


@app.post("/tasks/{task_id}/dependencies/{depends_on_id}",
          response_model=DependencyResponse, status_code=201)
def add_dependency(task_id: int, depends_on_id: int,
                   db: Session = Depends(get_db)):

    task = db.query(Task).filter(Task.id == task_id).first()
    dependency = db.query(Task).filter(Task.id == depends_on_id).first()

    if not task or not dependency:
        raise HTTPException(status_code=404, detail="Task not found")

    if task_id == depends_on_id:
        raise HTTPException(status_code=400,
                            detail="A task cannot depend on itself")

    existing = db.query(Dependency).filter(
        Dependency.task_id == task_id,
        Dependency.depends_on_id == depends_on_id
    ).first()

    if existing:
        raise HTTPException(status_code=409,
                            detail="Dependency already exists")

    if has_cycle(db, task_id, depends_on_id):
        raise HTTPException(status_code=400,
                            detail="Circular dependency detected")

    new_dependency = Dependency(
        task_id=task_id,
        depends_on_id=depends_on_id
    )

    db.add(new_dependency)
    db.commit()
    db.refresh(new_dependency)

    return new_dependency


@app.get("/tasks/{task_id}/dependencies")
def get_dependencies(task_id: int, db: Session = Depends(get_db)):

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return db.query(Dependency).filter(
        Dependency.task_id == task_id
    ).all()
