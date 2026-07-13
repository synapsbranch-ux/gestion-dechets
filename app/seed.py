from datetime import date
from decimal import Decimal
from sqlalchemy import select
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import (
    CollectionRequest, Equipment, FinancialEntry, Incident, Member,
    Notification, Route, SortingBatch, StockItem, User, Weighing,
)

settings = get_settings()

USERS = [
    ("Administrateur COEVAD", "admin@coevad.ht", "admin123", "admin", "Direction centrale"),
    ("Direction générale", "direction@coevad.ht", "direction123", "direction", "Direction centrale"),
    ("Responsable collecte", "collecte@coevad.ht", "collecte123", "collecte", "Cellule Delmas"),
    ("Responsable tri", "tri@coevad.ht", "tri123", "tri", "Centre de tri principal"),
    ("Comptable", "compta@coevad.ht", "compta123", "compta", "Direction centrale"),
]


def seed() -> None:
    if not settings.auto_seed:
        return
    db = SessionLocal()
    try:
        users_to_seed = USERS
        if settings.environment.lower() == "production":
            if len(settings.admin_password) < 12 or settings.admin_password == "admin123":
                raise RuntimeError("ADMIN_PASSWORD doit contenir au moins 12 caractères en production")
            users_to_seed = [(settings.admin_name, settings.admin_email.lower(), settings.admin_password, "admin", "Direction centrale")]
        for name, email, password, role, cell in users_to_seed:
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(name=name, email=email, password_hash=hash_password(password), role=role, cell=cell, is_active=True))
        db.flush()

        if not db.scalar(select(Member.id).limit(1)):
            db.add_all([
                Member(code="COE-00128", name="Jean Louis", phone="+509 3700 1122", cell="Delmas", category="Membre travailleur", shares=5, status="Actif", joined=date(2026,1,12)),
                Member(code="COE-00129", name="Marie Dorcely", phone="+509 3800 2233", cell="Pétion-Ville", category="Membre associé", shares=3, status="Actif", joined=date(2026,2,3)),
                Member(code="COE-00130", name="Samuel Pierre", phone="+509 3900 3344", cell="Croix-des-Bouquets", category="Membre travailleur", shares=4, status="Suspendu", joined=date(2026,2,18)),
            ])

        if not db.scalar(select(CollectionRequest.id).limit(1)):
            db.add_all([
                CollectionRequest(code="COL-2026-0386", client="Hôtel Bellevue", phone="+509 3701 1100", zone="Pétion-Ville", waste_type="Plastique & carton", frequency="Hebdomadaire", scheduled_date=date(2026,7,13), estimated_volume=Decimal("320"), status="Planifiée"),
                CollectionRequest(code="COL-2026-0387", client="Marché Delmas 33", phone="+509 3801 2200", zone="Delmas", waste_type="Déchets organiques", frequency="Ponctuelle", scheduled_date=date(2026,7,13), estimated_volume=Decimal("540"), status="En cours"),
            ])

        if not db.scalar(select(Route.id).limit(1)):
            route1 = Route(code="TRN-2026-081", route_date=date(2026,7,13), zone="Delmas 33", vehicle="CV-004", driver="Wesner Joseph", team="Équipe A", stops=8, fuel_liters=Decimal("18"), status="En cours")
            route2 = Route(code="TRN-2026-080", route_date=date(2026,7,12), zone="Tabarre", vehicle="CV-001", driver="Michel Paul", team="Équipe C", stops=10, fuel_liters=Decimal("20"), status="Terminée")
            db.add_all([route1, route2]); db.flush()
            weighing1 = Weighing(code="PES-2026-084", route_id=route2.id, gross_weight=Decimal("3820"), tare_weight=Decimal("3280"), net_weight=Decimal("540"), material="Mixte", agent="R. Charles", weighing_date=date(2026,7,12), status="Validée")
            weighing2 = Weighing(code="PES-2026-085", route_id=route1.id, gross_weight=Decimal("3550"), tare_weight=Decimal("3280"), net_weight=Decimal("270"), material="Plastique", agent="R. Charles", weighing_date=date(2026,7,13), status="Validée")
            db.add_all([weighing1, weighing2]); db.flush()
            db.add_all([
                SortingBatch(code="TRI-2026-041", weighing_id=weighing1.id, received_weight=Decimal("540"), recovered_weight=Decimal("405"), rejected_weight=Decimal("135"), category="PET / HDPE / carton", team="Tri A", sorting_date=date(2026,7,12), status="Terminé"),
                SortingBatch(code="TRI-2026-042", weighing_id=weighing2.id, received_weight=Decimal("270"), recovered_weight=Decimal("210"), rejected_weight=Decimal("60"), category="Plastique", team="Tri B", sorting_date=date(2026,7,13), status="En traitement"),
            ])

        if not db.scalar(select(StockItem.id).limit(1)):
            db.add_all([
                StockItem(code="STK-PET", item="Plastique PET trié", category="Matière triée", quantity=Decimal("1260"), unit="kg", minimum_quantity=Decimal("400"), location="Entrepôt A", status="Disponible"),
                StockItem(code="STK-COMP", item="Compost conditionné", category="Produit fini", quantity=Decimal("120"), unit="sacs", minimum_quantity=Decimal("50"), location="Entrepôt B", status="Disponible"),
                StockItem(code="STK-EPI", item="Gants de protection", category="EPI", quantity=Decimal("18"), unit="paires", minimum_quantity=Decimal("30"), location="Magasin central", status="Stock faible"),
            ])

        if not db.scalar(select(FinancialEntry.id).limit(1)):
            db.add_all([
                FinancialEntry(code="REC-2026-061", entry_type="Recette", category="Contrat de collecte", label="Hôtel Bellevue", amount=Decimal("75000"), currency="HTG", payment_method="Virement", entry_date=date(2026,7,10), status="Validée"),
                FinancialEntry(code="DEP-2026-044", entry_type="Dépense", category="Carburant", label="Approvisionnement véhicules", amount=Decimal("28500"), currency="HTG", payment_method="Caisse", entry_date=date(2026,7,11), status="Validée"),
                FinancialEntry(code="REC-2026-062", entry_type="Recette", category="Vente de compost", label="Ferme Saint-Marc", amount=Decimal("42000"), currency="HTG", payment_method="MonCash", entry_date=date(2026,7,12), status="En attente"),
            ])

        if not db.scalar(select(Equipment.id).limit(1)):
            db.add_all([
                Equipment(code="EQ-CV004", name="Camion collecte CV-004", equipment_type="Véhicule", location="Cellule Delmas", condition="Bon", next_maintenance=date(2026,8,5), assigned_to="Wesner Joseph", status="En service"),
                Equipment(code="EQ-BR001", name="Broyeur plastique", equipment_type="Machine", location="Centre principal", condition="À surveiller", next_maintenance=date(2026,7,20), assigned_to="Équipe technique", status="En service"),
            ])

        if not db.scalar(select(Incident.id).limit(1)):
            db.add_all([
                Incident(code="INC-2026-014", incident_type="Accident mineur", location="Centre de tri", person_or_team="Samuel Pierre", incident_date=date(2026,7,9), severity="Faible", corrective_action="Premiers soins et rappel EPI", status="Clôturé"),
                Incident(code="INC-2026-015", incident_type="Panne véhicule", location="Delmas", person_or_team="Équipe A", incident_date=date(2026,7,12), severity="Moyenne", corrective_action="Diagnostic garage partenaire", status="En suivi"),
            ])

        if not db.scalar(select(Notification.id).limit(1)):
            db.add_all([
                Notification(title="Stock faible", message="Les gants de protection sont sous le seuil minimum."),
                Notification(title="Maintenance à prévoir", message="Le broyeur plastique doit être inspecté avant le 20 juillet."),
                Notification(title="Tournée en cours", message="La tournée TRN-2026-081 a démarré à Delmas 33."),
            ])
        db.commit()
        print("Données initiales COEVAD prêtes.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
