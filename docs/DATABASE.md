# Schéma PostgreSQL COEVAD

Les tables sont créées par Alembic au déploiement avec :

```bash
alembic upgrade head
```

## Tables

| Table | Rôle |
|---|---|
| `users` | Employés, rôles et accès |
| `members` | Registre des membres de la coopérative |
| `collection_requests` | Demandes et contrats de collecte |
| `routes` | Tournées, équipes, véhicules et carburant |
| `weighings` | Poids brut, tare et poids net |
| `sorting_batches` | Lots de tri, récupération et rejets |
| `stock_items` | Matières, produits, consommables et EPI |
| `financial_entries` | Recettes et dépenses |
| `equipment` | Parc d’équipements et maintenance |
| `incidents` | Incidents, gravité et actions correctives |
| `notifications` | Alertes globales ou par utilisateur |
| `audit_logs` | Journal des actions sensibles |

## Relations principales

```mermaid
erDiagram
    USERS ||--o{ NOTIFICATIONS : reçoit
    USERS ||--o{ AUDIT_LOGS : effectue
    ROUTES ||--o{ WEIGHINGS : contient
    WEIGHINGS ||--o{ SORTING_BATCHES : alimente
```

La migration initiale se trouve dans `alembic/versions/`.
