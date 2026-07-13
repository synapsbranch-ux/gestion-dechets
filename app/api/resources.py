from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any
from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies import get_current_user
from app.models import (
    CollectionRequest, Equipment, FinancialEntry, Incident, Member, Route,
    SortingBatch, StockItem, User, Weighing,
)
from app.core.security import hash_password
from app.services import add_audit, commit_or_409, get_or_404, serialize_model

router = APIRouter(prefix="/api/resources", tags=["Ressources COEVAD"])
ALL = {"admin", "direction", "collecte", "tri", "compta"}


@dataclass(frozen=True)
class ResourceSpec:
    model: type
    label: str
    read_roles: set[str]
    write_roles: set[str]
    fields: set[str]
    aliases: dict[str, str] = field(default_factory=dict)
    numeric: set[str] = field(default_factory=set)
    dates: set[str] = field(default_factory=set)


SPECS: dict[str, ResourceSpec] = {
    "members": ResourceSpec(Member, "Membres", {"admin","direction"}, {"admin","direction"},
        {"code","name","phone","cell","category","shares","status","joined"}, numeric={"shares"}, dates={"joined"}),
    "collections": ResourceSpec(CollectionRequest, "Demandes de collecte", {"admin","direction","collecte"}, {"admin","direction","collecte"},
        {"code","client","phone","zone","waste_type","frequency","scheduled_date","estimated_volume","status"},
        aliases={"type":"waste_type","date":"scheduled_date","volume":"estimated_volume"}, numeric={"estimated_volume"}, dates={"scheduled_date"}),
    "routes": ResourceSpec(Route, "Tournées", {"admin","direction","collecte"}, {"admin","direction","collecte"},
        {"code","route_date","zone","vehicle","driver","team","stops","fuel_liters","status"},
        aliases={"date":"route_date","fuel":"fuel_liters"}, numeric={"stops","fuel_liters"}, dates={"route_date"}),
    "weighings": ResourceSpec(Weighing, "Pesées", {"admin","direction","collecte","tri"}, {"admin","direction","collecte","tri"},
        {"code","route_id","gross_weight","tare_weight","net_weight","material","agent","weighing_date","status"},
        aliases={"gross":"gross_weight","tare":"tare_weight","net":"net_weight","date":"weighing_date"},
        numeric={"route_id","gross_weight","tare_weight","net_weight"}, dates={"weighing_date"}),
    "sorting": ResourceSpec(SortingBatch, "Lots de tri", {"admin","direction","tri"}, {"admin","direction","tri"},
        {"code","weighing_id","received_weight","recovered_weight","rejected_weight","category","team","sorting_date","status"},
        aliases={"received":"received_weight","recovered":"recovered_weight","rejected":"rejected_weight","date":"sorting_date"},
        numeric={"weighing_id","received_weight","recovered_weight","rejected_weight"}, dates={"sorting_date"}),
    "stock": ResourceSpec(StockItem, "Stocks", {"admin","direction","tri","compta"}, {"admin","direction","tri"},
        {"code","item","category","quantity","unit","minimum_quantity","location","status"},
        aliases={"min":"minimum_quantity"}, numeric={"quantity","minimum_quantity"}),
    "finance": ResourceSpec(FinancialEntry, "Finances", {"admin","direction","compta"}, {"admin","direction","compta"},
        {"code","entry_type","category","label","amount","currency","payment_method","entry_date","status"},
        aliases={"type":"entry_type","method":"payment_method","date":"entry_date"}, numeric={"amount"}, dates={"entry_date"}),
    "equipment": ResourceSpec(Equipment, "Équipements", {"admin","direction","collecte","tri"}, {"admin","direction","collecte","tri"},
        {"code","name","equipment_type","location","condition","next_maintenance","assigned_to","status"},
        aliases={"type":"equipment_type","nextMaintenance":"next_maintenance","assigned":"assigned_to"}, dates={"next_maintenance"}),
    "incidents": ResourceSpec(Incident, "Incidents", {"admin","direction","collecte","tri"}, {"admin","direction","collecte","tri"},
        {"code","incident_type","location","person_or_team","incident_date","severity","corrective_action","status"},
        aliases={"type":"incident_type","person":"person_or_team","date":"incident_date","action":"corrective_action"}, dates={"incident_date"}),
    "employees": ResourceSpec(User, "Employés & accès", {"admin"}, {"admin"},
        {"name","email","role","cell","is_active","password"}, aliases={"status":"is_active"}),
}


def get_spec(resource: str) -> ResourceSpec:
    spec = SPECS.get(resource)
    if not spec:
        raise HTTPException(status_code=404, detail="Module inconnu")
    return spec


def ensure_role(user: User, roles: set[str]) -> None:
    if user.role not in roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès refusé pour ce rôle")


def normalize_payload(resource: str, spec: ResourceSpec, payload: dict[str, Any], db: Session) -> dict[str, Any]:
    normalized: dict[str, Any] = {}
    for key, value in payload.items():
        db_key = spec.aliases.get(key, key)
        if db_key not in spec.fields:
            continue
        if db_key in spec.numeric and value not in (None, ""):
            value = int(value) if db_key in {"shares","stops","route_id","weighing_id"} else Decimal(str(value))
        if db_key in spec.dates and isinstance(value, str):
            value = date.fromisoformat(value)
        normalized[db_key] = value

    if resource == "weighings":
        route_code = payload.get("route")
        if route_code:
            route = db.scalar(select(Route).where(Route.code == route_code))
            if not route:
                raise HTTPException(status_code=422, detail="La tournée indiquée est introuvable")
            normalized["route_id"] = route.id
        gross = Decimal(str(normalized.get("gross_weight", 0)))
        tare = Decimal(str(normalized.get("tare_weight", 0)))
        normalized["net_weight"] = max(Decimal("0"), gross - tare)

    if resource == "sorting":
        weighing_code = payload.get("weighing")
        if weighing_code:
            weighing = db.scalar(select(Weighing).where(Weighing.code == weighing_code))
            if not weighing:
                raise HTTPException(status_code=422, detail="La pesée indiquée est introuvable")
            normalized["weighing_id"] = weighing.id
        received = Decimal(str(normalized.get("received_weight", 0)))
        recovered = Decimal(str(normalized.get("recovered_weight", 0)))
        normalized["rejected_weight"] = max(Decimal("0"), received - recovered)

    if resource == "stock":
        quantity = Decimal(str(normalized.get("quantity", 0)))
        minimum = Decimal(str(normalized.get("minimum_quantity", 0)))
        if quantity <= minimum:
            normalized["status"] = "Stock faible"

    if resource == "employees":
        if "email" in normalized:
            normalized["email"] = str(normalized["email"]).lower()
        status_value = payload.get("status")
        if status_value is not None:
            normalized["is_active"] = status_value in (True, "Actif", "true", "1", 1)
        password = normalized.pop("password", None)
        if password:
            normalized["password_hash"] = hash_password(str(password))

    return normalized


def public_record(resource: str, obj: Any, db: Session) -> dict[str, Any]:
    data = serialize_model(obj)
    if resource == "collections":
        data.update(type=data.pop("waste_type"), date=data.pop("scheduled_date"), volume=data.pop("estimated_volume"))
    elif resource == "routes":
        data.update(date=data.pop("route_date"), fuel=data.pop("fuel_liters"))
    elif resource == "weighings":
        route = db.get(Route, obj.route_id) if obj.route_id else None
        data.update(route=route.code if route else "", gross=data.pop("gross_weight"), tare=data.pop("tare_weight"), net=data.pop("net_weight"), date=data.pop("weighing_date"))
    elif resource == "sorting":
        weighing = db.get(Weighing, obj.weighing_id) if obj.weighing_id else None
        data.update(weighing=weighing.code if weighing else "", received=data.pop("received_weight"), recovered=data.pop("recovered_weight"), rejected=data.pop("rejected_weight"), date=data.pop("sorting_date"))
    elif resource == "stock":
        data["min"] = data.pop("minimum_quantity")
    elif resource == "finance":
        data.update(type=data.pop("entry_type"), method=data.pop("payment_method"), date=data.pop("entry_date"))
    elif resource == "equipment":
        data.update(type=data.pop("equipment_type"), nextMaintenance=data.pop("next_maintenance"), assigned=data.pop("assigned_to"))
    elif resource == "incidents":
        data.update(type=data.pop("incident_type"), person=data.pop("person_or_team"), date=data.pop("incident_date"), action=data.pop("corrective_action"))
    elif resource == "employees":
        data.pop("password_hash", None)
        data["status"] = "Actif" if data.pop("is_active") else "Inactif"
    return data


@router.get("/{resource}")
def list_resources(resource: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    spec = get_spec(resource)
    ensure_role(user, spec.read_roles)
    records = db.scalars(select(spec.model).order_by(spec.model.id.desc())).all()
    return [public_record(resource, obj, db) for obj in records]


@router.post("/{resource}", status_code=201)
def create_resource(resource: str, request: Request, payload: dict[str, Any] = Body(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    spec = get_spec(resource)
    ensure_role(user, spec.write_roles)
    values = normalize_payload(resource, spec, payload, db)
    if resource == "employees" and "password_hash" not in values:
        raise HTTPException(status_code=422, detail="Un mot de passe initial est obligatoire")
    obj = spec.model(**values)
    db.add(obj)
    add_audit(db, user, "Création", spec.label, f"Création de {payload.get('code') or payload.get('name') or spec.label}", request)
    commit_or_409(db)
    db.refresh(obj)
    return public_record(resource, obj, db)


@router.put("/{resource}/{object_id}")
def update_resource(resource: str, object_id: int, request: Request, payload: dict[str, Any] = Body(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    spec = get_spec(resource)
    ensure_role(user, spec.write_roles)
    obj = get_or_404(db, spec.model, object_id)
    values = normalize_payload(resource, spec, payload, db)
    for key, value in values.items():
        setattr(obj, key, value)
    add_audit(db, user, "Modification", spec.label, f"Modification de {getattr(obj, 'code', None) or getattr(obj, 'name', object_id)}", request)
    commit_or_409(db)
    db.refresh(obj)
    return public_record(resource, obj, db)


@router.delete("/{resource}/{object_id}", status_code=204)
def delete_resource(resource: str, object_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    spec = get_spec(resource)
    ensure_role(user, spec.write_roles)
    obj = get_or_404(db, spec.model, object_id)
    label = getattr(obj, "code", None) or getattr(obj, "name", str(object_id))
    if resource == "employees" and obj.id == user.id:
        raise HTTPException(status_code=409, detail="Vous ne pouvez pas supprimer votre propre compte")
    add_audit(db, user, "Suppression", spec.label, f"Suppression de {label}", request)
    db.delete(obj)
    db.commit()
    return None
