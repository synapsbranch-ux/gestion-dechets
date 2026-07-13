from datetime import date, datetime
from decimal import Decimal
from typing import Any
from fastapi import HTTPException, Request, status
from sqlalchemy import inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models import AuditLog, User


def serialize_model(obj: Any) -> dict[str, Any]:
    data: dict[str, Any] = {}
    for column in inspect(obj).mapper.column_attrs:
        value = getattr(obj, column.key)
        if isinstance(value, (date, datetime)):
            value = value.isoformat()
        elif isinstance(value, Decimal):
            value = float(value)
        data[column.key] = value
    return data


def apply_payload(obj: Any, payload: dict[str, Any], allowed_fields: set[str], numeric_fields: set[str] | None = None, date_fields: set[str] | None = None) -> None:
    numeric_fields = numeric_fields or set()
    date_fields = date_fields or set()
    for key, value in payload.items():
        if key not in allowed_fields:
            continue
        if key in numeric_fields and value not in (None, ""):
            value = Decimal(str(value))
        if key in date_fields and isinstance(value, str):
            value = date.fromisoformat(value)
        setattr(obj, key, value)


def commit_or_409(db: Session, message: str = "Une valeur unique existe déjà") -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=message) from exc


def add_audit(db: Session, user: User, action: str, module: str, details: str, request: Request | None = None) -> None:
    db.add(AuditLog(
        user_id=user.id,
        user_name=user.name,
        action=action,
        module=module,
        details=details,
        ip_address=request.client.host if request and request.client else None,
    ))


def get_or_404(db: Session, model: type, object_id: int):
    obj = db.scalar(select(model).where(model.id == object_id))
    if not obj:
        raise HTTPException(status_code=404, detail="Enregistrement introuvable")
    return obj
