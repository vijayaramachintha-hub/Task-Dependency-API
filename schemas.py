
from pydantic import BaseModel


class TaskCreate(BaseModel):
    title: str


class TaskResponse(BaseModel):
    id: int
    title: str

    class Config:
        from_attributes = True


class DependencyResponse(BaseModel):
    id: int
    task_id: int
    depends_on_id: int

    class Config:
        from_attributes = True
