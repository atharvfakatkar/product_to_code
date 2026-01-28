import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    JSON,
    UUID,
    Column,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class ProjectStatusEnum(str, Enum):  # type: ignore[misc]
    DRAFT = "DRAFT"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class RunStatusEnum(str, Enum):  # type: ignore[misc]
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    # In a fuller implementation this would reference a users table.
    user_id = Column(UUID(as_uuid=True), nullable=True)
    status = Column(String(32), nullable=False, default=ProjectStatusEnum.DRAFT.value)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Optional: store the original raw product request at intake time.
    raw_product_request = Column(Text, nullable=False)

    runs = relationship("Run", back_populates="project", cascade="all, delete-orphan")


class Run(Base):
    __tablename__ = "runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    status = Column(String(32), nullable=False, default=RunStatusEnum.RUNNING.value)
    current_step = Column(String(64), nullable=True)
    checkpointer_thread_id = Column(String(255), nullable=True)

    # Minimal serialized version of the AgentState at intake time.
    # This will be replaced/augmented by LangGraph's own checkpointing.
    state_snapshot = Column(JSON, nullable=False)

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="runs")


