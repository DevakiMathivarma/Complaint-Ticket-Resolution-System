# models.py

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, CheckConstraint
from sqlalchemy.orm import relationship
from app.db import Base
import enum


# user role enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    AGENT = "agent"
    CUSTOMER = "customer"


# priority enum

class PriorityEnum(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# complaint status enum

class ComplaintStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


# user model

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.CUSTOMER)
    created_at = Column(DateTime, default=datetime.utcnow)

    complaints = relationship("Complaint", back_populates="customer", cascade="all, delete-orphan")
    assigned_tickets = relationship("Ticket", back_populates="agent")


# complaint model

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    priority = Column(Enum(PriorityEnum), nullable=False)
    status = Column(Enum(ComplaintStatus), nullable=False, default=ComplaintStatus.OPEN)

    customer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("length(title) > 0", name="title_not_empty"),
    )

    customer = relationship("User", back_populates="complaints")
    ticket = relationship("Ticket", back_populates="complaint", uselist=False, cascade="all, delete-orphan")


# ticket model

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    complaint_id = Column(Integer, ForeignKey("complaints.id", ondelete="CASCADE"), unique=True, nullable=False)
    agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    assigned_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    complaint = relationship("Complaint", back_populates="ticket")
    agent = relationship("User", back_populates="assigned_tickets")

    resolutions = relationship("Resolution", back_populates="ticket", cascade="all, delete-orphan")
    histories = relationship("TicketHistory", back_populates="ticket", cascade="all, delete-orphan")


# resolution model

class Resolution(Base):
    __tablename__ = "resolutions"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)

    resolution_note = Column(Text, nullable=False)

    resolved_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    resolved_at = Column(DateTime, default=datetime.utcnow)

    ticket = relationship("Ticket", back_populates="resolutions")


# ticket history model

class TicketHistory(Base):
    __tablename__ = "ticket_history"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)

    action = Column(String(100), nullable=False)

    performed_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    remarks = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    ticket = relationship("Ticket", back_populates="histories")