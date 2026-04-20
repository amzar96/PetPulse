import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_current_user
from src.domains.tasks.schemas import TaskComplete, TaskCreate, TaskResponse, TaskUpdate
from src.domains.tasks.service import TaskService
from src.domains.users.models import User
from src.shared.schemas.response import PaginatedResponse, ResponseModel
from src.utils.db import get_db

router = APIRouter(tags=["tasks"])
logger = logging.getLogger(__name__)


def get_task_service(db: Session = Depends(get_db)) -> TaskService:
    return TaskService(db)


@router.get("/bookings/{booking_id}/tasks", response_model=PaginatedResponse[TaskResponse])
def list_tasks(
    booking_id: str,
    user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    tasks = service.get_tasks_by_booking(booking_id, user)
    return PaginatedResponse(data=tasks, total=len(tasks), page=1, page_size=len(tasks))


@router.post(
    "/bookings/{booking_id}/tasks",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    booking_id: str,
    payload: TaskCreate,
    user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    try:
        task = service.create_task(booking_id, payload, user)
        return ResponseModel(data=task, message="Task created successfully")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/tasks/{task_id}", response_model=ResponseModel[TaskResponse])
def get_task(
    task_id: str,
    user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    task = service.get_task_by_id(task_id, user)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return ResponseModel(data=task, message="success")


@router.put("/tasks/{task_id}", response_model=ResponseModel[TaskResponse])
def update_task(
    task_id: str,
    payload: TaskUpdate,
    user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    task = service.update_task(task_id, payload, user)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return ResponseModel(data=task, message="Task updated successfully")


@router.post("/tasks/{task_id}/complete", response_model=ResponseModel[TaskResponse])
def complete_task(
    task_id: str,
    payload: TaskComplete,
    user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    try:
        task = service.complete_task(task_id, payload, user)
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return ResponseModel(data=task, message="Task completed successfully")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/tasks/{task_id}", response_model=ResponseModel[None])
def delete_task(
    task_id: str,
    user: User = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
):
    deleted = service.delete_task(task_id, user)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return ResponseModel(data=None, message="Task deleted successfully")
