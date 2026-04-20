import logging

from sqlalchemy.orm import Session

from src.domains.services.models import SitterService
from src.domains.services.schemas import ServiceCreate, ServiceUpdate
from src.domains.users.models import User

logger = logging.getLogger(__name__)


class SitterServiceService:
    def __init__(self, db: Session):
        self.db = db

    def get_services_by_sitter(self, user: User) -> list[SitterService]:
        return (
            self.db.query(SitterService)
            .filter(SitterService.sitter_id == user.id, SitterService.is_deleted == False)  # noqa: E712
            .order_by(SitterService.task_name)
            .all()
        )

    def get_service_by_id(self, service_id: str, user: User) -> SitterService | None:
        return (
            self.db.query(SitterService)
            .filter(
                SitterService.id == service_id,
                SitterService.sitter_id == user.id,
                SitterService.is_deleted == False,  # noqa: E712
            )
            .first()
        )

    def get_services_by_sitter_id(self, sitter_id: str) -> list[SitterService]:
        return (
            self.db.query(SitterService)
            .filter(SitterService.sitter_id == sitter_id, SitterService.is_deleted == False)  # noqa: E712
            .order_by(SitterService.task_name)
            .all()
        )

    def create_service(self, payload: ServiceCreate, user: User) -> SitterService:
        sitter_service = SitterService(**payload.model_dump(), sitter_id=user.id)
        self.db.add(sitter_service)
        self.db.commit()
        self.db.refresh(sitter_service)
        logger.info("service created", extra={"service_id": sitter_service.id, "sitter_id": user.id})
        return sitter_service

    def update_service(self, service_id: str, payload: ServiceUpdate, user: User) -> SitterService | None:
        sitter_service = self.get_service_by_id(service_id, user)
        if not sitter_service:
            return None

        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(sitter_service, field, value)

        self.db.commit()
        self.db.refresh(sitter_service)
        return sitter_service

    def delete_service(self, service_id: str, user: User) -> bool:
        sitter_service = self.get_service_by_id(service_id, user)
        if not sitter_service:
            return False

        sitter_service.is_deleted = True
        self.db.commit()
        return True
