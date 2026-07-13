# COEVAD FatraPro — FastAPI + PostgreSQL + Railway

Application intégrée pour gérer les opérations de COEVAD : frontend HTML/CSS/JavaScript servi par FastAPI, API REST, authentification, rôles, PostgreSQL et migrations Alembic.

## Fonctions incluses

- Connexion sécurisée par cookie JWT HTTP-only
- Mots de passe hachés avec Argon2
- Autorisations contrôlées côté serveur
- Membres et employés
- Demandes de collecte et tournées
- Pesées avec calcul automatique du poids net
- Lots de tri avec calcul automatique des rejets
- Stocks et alertes de seuil
- Recettes et dépenses
- Équipements et maintenance
- Incidents et sécurité
- Notifications
- Journal d’audit
- Exports CSV dans le navigateur
- Documentation API automatique `/docs`
- Migration automatique de la base au démarrage

## Structure

```text
app/
├── api/                 # Routes d’authentification, CRUD et dashboard
├── core/                # Configuration, base de données et sécurité
├── static/              # Frontend intégré
├── main.py              # Application FastAPI
├── models.py            # Tables SQLAlchemy
├── seed.py              # Données initiales
└── services.py          # Sérialisation, audit et utilitaires
alembic/                 # Migrations PostgreSQL
Dockerfile
railway.toml
requirements.txt
```

## Lancement local

### 1. Créer l’environnement Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Sous Windows :

```powershell
.venv\Scripts\activate
```

### 2. Configurer l’application

```bash
cp .env.example .env
```

La configuration locale utilise SQLite pour faciliter les essais. Railway utilisera PostgreSQL.

### 3. Créer les tables et les données de démonstration

```bash
alembic upgrade head
python -m app.seed
```

### 4. Démarrer

```bash
uvicorn app.main:app --reload
```

Ouvrir `http://127.0.0.1:8000`.

Documentation API : `http://127.0.0.1:8000/docs`.

## Comptes locaux de démonstration

| Profil | Courriel | Mot de passe |
|---|---|---|
| Administrateur | `admin@coevad.ht` | `admin123` |
| Direction | `direction@coevad.ht` | `direction123` |
| Collecte | `collecte@coevad.ht` | `collecte123` |
| Tri & stocks | `tri@coevad.ht` | `tri123` |
| Comptabilité | `compta@coevad.ht` | `compta123` |

Ces comptes ne sont pas créés lorsque `ENVIRONMENT=production`.

# Déploiement sur Railway

## 1. Publier le projet sur GitHub

Depuis le dossier du projet :

```bash
git init
git add .
git commit -m "Initialisation COEVAD FatraPro"
git branch -M main
git remote add origin URL_DE_VOTRE_DEPOT
git push -u origin main
```

## 2. Créer le projet Railway

1. Créer un nouveau projet Railway.
2. Ajouter une base **PostgreSQL** avec `+ New` → `Database` → `PostgreSQL`.
3. Ajouter un service depuis le dépôt GitHub.

## 3. Ajouter les variables au service FastAPI

```text
DATABASE_URL=${{Postgres.DATABASE_URL}}
ENVIRONMENT=production
SECRET_KEY=une-cle-aleatoire-tres-longue-de-32-caracteres-minimum
COOKIE_SECURE=true
AUTO_SEED=true
ADMIN_NAME=Administrateur COEVAD
ADMIN_EMAIL=votre-adresse@domaine.ht
ADMIN_PASSWORD=un-mot-de-passe-fort-de-12-caracteres-minimum
```

`Postgres` doit correspondre exactement au nom du service PostgreSQL dans Railway.

## 4. Déployer

Railway utilisera le `Dockerfile` et `railway.toml`. Le démarrage exécute :

```bash
alembic upgrade head
python -m app.seed
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Les migrations créent automatiquement toutes les tables dans PostgreSQL. Le script de données initiales crée uniquement le premier administrateur en production.

## 5. Générer le domaine public

Dans le service FastAPI : `Settings` → `Networking` → `Generate Domain`.

## Après le premier déploiement

- Connectez-vous avec `ADMIN_EMAIL` et `ADMIN_PASSWORD`.
- Créez les autres employés dans **Employés & accès**.
- Vous pouvez mettre `AUTO_SEED=false` après la création du premier compte.
- Activez les sauvegardes Railway pour PostgreSQL.
- Remplacez périodiquement `SECRET_KEY` avec prudence : cela déconnecte les sessions existantes.

## Limites à corriger avant une exploitation institutionnelle

- Ajouter la réinitialisation de mot de passe par courriel.
- Ajouter la double authentification.
- Ajouter les pièces jointes dans un stockage objet S3 compatible.
- Ajouter la validation à deux niveaux des pesées et écritures financières.
- Ajouter des tests fonctionnels complets et une politique de conservation des données.
- Faire auditer la sécurité avant d’enregistrer des données personnelles réelles.
