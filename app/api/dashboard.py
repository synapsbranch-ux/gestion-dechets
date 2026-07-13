from datetime import date, timedelta
from decimal import Decimal
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies import get_current_user
from app.models import (
    AuditLog, CollectionRequest, Equipment, FinancialEntry, Incident,
    Notification, SortingBatch, StockItem, User, Weighing,
)
from app.services import serialize_model

router = APIRouter(prefix="/api", tags=["Tableau de bord"])


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    net_collected = db.scalar(select(func.coalesce(func.sum(Weighing.net_weight), 0))) or Decimal("0")
    recovered = db.scalar(select(func.coalesce(func.sum(SortingBatch.recovered_weight), 0))) or Decimal("0")
    active_requests = db.scalar(select(func.count()).select_from(CollectionRequest).where(CollectionRequest.status.notin_(["Terminée", "Annulée"]))) or 0
    revenue = db.scalar(select(func.coalesce(func.sum(FinancialEntry.amount), 0)).where(FinancialEntry.entry_type == "Recette", FinancialEntry.status == "Validée")) or Decimal("0")
    expenses = db.scalar(select(func.coalesce(func.sum(FinancialEntry.amount), 0)).where(FinancialEntry.entry_type == "Dépense", FinancialEntry.status == "Validée")) or Decimal("0")
    low_stock = db.scalars(select(StockItem).where(StockItem.quantity <= StockItem.minimum_quantity).limit(5)).all()
    maintenance_limit = date.today() + timedelta(days=14)
    maintenance = db.scalars(select(Equipment).where(Equipment.next_maintenance <= maintenance_limit).limit(5)).all()
    incidents = db.scalars(select(Incident).where(Incident.status != "Clôturé").limit(5)).all()
    audit = db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(8)).all()
    return {
        "net_collected": float(net_collected),
        "recovered": float(recovered),
        "valorization_rate": round(float(recovered / net_collected * 100), 1) if net_collected else 0,
        "active_requests": active_requests,
        "balance": float(revenue - expenses),
        "alerts": {
            "low_stock": [serialize_model(x) for x in low_stock],
            "maintenance": [serialize_model(x) for x in maintenance],
            "incidents": [serialize_model(x) for x in incidents],
        },
        "recent_audit": [serialize_model(x) for x in audit],
        "chart": {
            "labels": ["Fév", "Mars", "Avr", "Mai", "Juin", "Juil"],
            "collected": [320, 450, 380, 610, 540, float(net_collected)],
            "recovered": [210, 330, 290, 420, 405, float(recovered)],
        },
    }


@router.get("/notifications")
def notifications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(
        select(Notification)
        .where((Notification.user_id == user.id) | (Notification.user_id.is_(None)))
        .order_by(Notification.id.desc())
        .limit(30)
    ).all()
    return [serialize_model(x) for x in rows]


@router.post("/notifications/read-all")
def mark_notifications_read(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(select(Notification).where((Notification.user_id == user.id) | (Notification.user_id.is_(None)))).all()
    for row in rows:
        row.is_read = True
    db.commit()
    return {"message": "Notifications marquées comme lues"}


@router.get("/audit")
def audit_logs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role not in {"admin", "direction"}:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Accès refusé")
    rows = db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(500)).all()
    return [serialize_model(x) for x in rows]
