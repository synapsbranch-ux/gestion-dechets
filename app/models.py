from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    cell: Mapped[str] = mapped_column(String(150), default="Direction centrale", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Member(Base, TimestampMixin):
    __tablename__ = "members"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(40), nullable=False)
    cell: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    shares: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Actif", index=True, nullable=False)
    joined: Mapped[date] = mapped_column(Date, nullable=False)


class CollectionRequest(Base, TimestampMixin):
    __tablename__ = "collection_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    client: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(40), nullable=False)
    zone: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    waste_type: Mapped[str] = mapped_column(String(100), nullable=False)
    frequency: Mapped[str] = mapped_column(String(50), nullable=False)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False)
    estimated_volume: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Reçue", index=True, nullable=False)


class Route(Base, TimestampMixin):
    __tablename__ = "routes"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    route_date: Mapped[date] = mapped_column(Date, nullable=False)
    zone: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    vehicle: Mapped[str] = mapped_column(String(80), nullable=False)
    driver: Mapped[str] = mapped_column(String(150), nullable=False)
    team: Mapped[str] = mapped_column(String(100), nullable=False)
    stops: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fuel_liters: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Planifiée", index=True, nullable=False)
    weighings: Mapped[list["Weighing"]] = relationship(back_populates="route", cascade="all, delete-orphan")


class Weighing(Base, TimestampMixin):
    __tablename__ = "weighings"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    route_id: Mapped[int | None] = mapped_column(ForeignKey("routes.id", ondelete="SET NULL"), nullable=True, index=True)
    gross_weight: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    tare_weight: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    net_weight: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    material: Mapped[str] = mapped_column(String(100), nullable=False)
    agent: Mapped[str] = mapped_column(String(150), nullable=False)
    weighing_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="À valider", index=True, nullable=False)
    route: Mapped[Route | None] = relationship(back_populates="weighings")
    sorting_batches: Mapped[list["SortingBatch"]] = relationship(back_populates="weighing", cascade="all, delete-orphan")


class SortingBatch(Base, TimestampMixin):
    __tablename__ = "sorting_batches"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    weighing_id: Mapped[int | None] = mapped_column(ForeignKey("weighings.id", ondelete="SET NULL"), nullable=True, index=True)
    received_weight: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    recovered_weight: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    rejected_weight: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    category: Mapped[str] = mapped_column(String(180), nullable=False)
    team: Mapped[str] = mapped_column(String(100), nullable=False)
    sorting_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="À traiter", index=True, nullable=False)
    weighing: Mapped[Weighing | None] = relationship(back_populates="sorting_batches")


class StockItem(Base, TimestampMixin):
    __tablename__ = "stock_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    item: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    unit: Mapped[str] = mapped_column(String(30), nullable=False)
    minimum_quantity: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    location: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Disponible", index=True, nullable=False)


class FinancialEntry(Base, TimestampMixin):
    __tablename__ = "financial_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    entry_type: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(16, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="HTG", nullable=False)
    payment_method: Mapped[str] = mapped_column(String(40), nullable=False)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Brouillon", index=True, nullable=False)


class Equipment(Base, TimestampMixin):
    __tablename__ = "equipment"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    equipment_type: Mapped[str] = mapped_column(String(80), nullable=False)
    location: Mapped[str] = mapped_column(String(150), nullable=False)
    condition: Mapped[str] = mapped_column(String(40), nullable=False)
    next_maintenance: Mapped[date] = mapped_column(Date, nullable=False)
    assigned_to: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="En service", index=True, nullable=False)


class Incident(Base, TimestampMixin):
    __tablename__ = "incidents"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    incident_type: Mapped[str] = mapped_column(String(100), nullable=False)
    location: Mapped[str] = mapped_column(String(150), nullable=False)
    person_or_team: Mapped[str] = mapped_column(String(150), nullable=False)
    incident_date: Mapped[date] = mapped_column(Date, nullable=False)
    severity: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    corrective_action: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Signalé", index=True, nullable=False)


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    user_name: Mapped[str] = mapped_column(String(150), nullable=False)
    action: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    module: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
