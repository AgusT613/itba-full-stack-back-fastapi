# ITBANK — Backend REST API

[![Python Version](https://img.shields.io/badge/python-3.13%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116%2B-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLModel](https://img.shields.io/badge/SQLModel-0.0.24-brightgreen.svg)](https://sqlmodel.tiangolo.com/)
[![Poetry](https://img.shields.io/badge/packaging-poetry-cyan.svg)](https://python-poetry.org/)
[![Tests](https://img.shields.io/badge/tests-86%20passed-success.svg)]()

> A fictitious homebanking backend web application built with **Python 3.13+** and **FastAPI**, developed as part of the **ITBA Full-Stack Web Development Course**.

---

## 📖 Table of Contents

- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [Architecture & Design](#-architecture--design)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Running the Server](#running-the-server)
    - [Running with Docker](#running-with-docker-)
    - [Simulating Cold Starts with Docker](#simulating-cold-starts-with-docker)
- [API Documentation](#-api-documentation)
  - [Interactive Docs](#interactive-docs)
  - [Endpoint Overview](#endpoint-overview)
- [Testing & Coverage](#-testing--coverage)
- [Developer Guide for AI Agents](#-developer-guide-for-ai-agents)
- [Author & Acknowledgments](#-author--acknowledgments)

---

## 🏦 Project Overview

**ITBANK** is a full-featured personal homebanking REST API designed to power modern financial frontend applications. It simulates core retail banking functions, including user account provisioning, funds transfers, credit/debit card management, loan underwriting with automatic disbursement, address books, and branch office directories.

The application follows a **3-Tier Layered Architecture** separating presentation (FastAPI routers), domain business rules (services), and data access (repositories), ensuring high testability, clean boundaries, and zero SQL Cartesian product issues.

---

## ✨ Key Features

- **🔐 Authentication & Registration:**
  - Secure user onboarding with password hashing using **Argon2id** (`pwdlib`).
  - Automated provisioning of a primary ITBANK checking account upon registration.
  - OAuth2 Password Bearer flow with JWT access token generation (`PyJWT`).
- **💼 Account Management:**
  - Manage primary and secondary bank accounts.
  - Dynamic banking alias generation using custom slug patterns (`{username}.word.word.word`).
  - Query accounts by ID, account number, or alias.
  - Full and partial account updates.
- **💸 Transfers & Balance Operations:**
  - Peer-to-peer balance transfers between accounts using banking aliases.
  - Direct balance deposits.
  - Complete transaction history with sender and receiver identity resolution.
- **💳 Card Management:**
  - Issue credit and debit cards linked to existing bank accounts.
  - Secure PIN hashing and card status management (active, blocked, expired).
  - Full and partial updates (e.g. cardholder name, status, expiration).
- **📊 Loans & Credit Facilities:**
  - Apply for loans with automatic interest rate calculations and total repayment schedules.
  - Instant principal disbursement directly into the applicant's linked bank account.
  - Track total and remaining installment schedules.
- **🏷️ Address Book (Saved Aliases):**
  - Save frequently used beneficiary aliases for quick access during transfers.
- **🏢 Public Directory:**
  - Public directory of physical branch offices.
- **📈 Dashboard Aggregator:**
  - Composite endpoint (`GET /api/itbank/homebanking/`) aggregating user profile details, primary accounts, active cards, and recent transfer logs in a single request.

---

## 🏛️ Architecture & Design

The backend implements a **3-Tier Layered Architecture** to separate concerns cleanly:

```mermaid
flowchart TD
    Client["Client / Frontend"] --> CORS["FastAPI CORSMiddleware"]
    CORS --> RootRouter["api_router (/api)"]

    subgraph Presentation["1. Presentation Layer (Routers)"]
        RootRouter --> AuthRouter["Auth Router (/auth)"]
        RootRouter --> PublicRouter["Public Router (/branch-offices)"]
        RootRouter --> HBRouter["Homebanking Router (/homebanking)"]
    end

    subgraph ServiceLayer["2. Service Layer (Business Logic & Orchestration)"]
        AuthRouter --> AuthService["AuthService"]
        PublicRouter --> BranchService["BranchService"]
        HBRouter --> HBService["HomebankingService"]
        HBRouter --> AccService["AccountService"]
        HBRouter --> TransferService["TransferService"]
        HBRouter --> CardService["CardService"]
        HBRouter --> LoanService["LoanService"]
        HBRouter --> AliasService["AliasService"]
    end

    subgraph Repositories["3. Data Access Layer (Repositories)"]
        AuthService --> UserRepo["UserRepository"]
        AuthService --> AccRepo["AccountRepository"]
        BranchService --> BranchRepo["BranchRepository"]
        HBService --> AccRepo
        HBService --> CardRepo["CardRepository"]
        HBService --> TransferRepo["TransferRepository"]
        HBService --> UserRepo
        AccService --> AccRepo
        TransferService --> TransferRepo
        TransferService --> AccRepo
        CardService --> CardRepo
        CardService --> AccRepo
        LoanService --> LoanRepo["LoanRepository"]
        LoanService --> AccRepo
        AliasService --> AliasRepo["AliasRepository"]
        AliasService --> AccRepo
    end

    Repositories --> SQLite[("SQLite Database")]
```

- **Routers (`src/routers/`):** Thin controllers handling HTTP requests, path/query validation, dependency injection, and HTTP responses. No database operations or business calculations are executed here.
- **Services (`src/services/`):** Encapsulate business logic, invariant checks (e.g. overdraft rules, self-transfer prevention), cross-repository coordination, and transaction commits. Raises domain exceptions from `src.exceptions`.
- **Repositories (`src/repositories/`):** Inherit from `BaseRepository[T]` to encapsulate all SQLModel / SQLAlchemy queries, ensuring clean joins and optimized lookups.
- **Exception Handlers (`src/handlers/`):** Global exception middleware converting domain exceptions (`BankingException`, `EntityNotFoundError`, `InsufficientFundsError`) into standard JSON responses (`{"detail": ...}`).

---

## 🛠️ Tech Stack

| Technology | Version / Spec | Purpose |
| :--- | :--- | :--- |
| **Python** | `>=3.13` | Modern Python execution runtime |
| **FastAPI** | `^0.116.1` | High-performance asynchronous web framework |
| **Uvicorn** | Integrated | ASGI web server |
| **SQLModel** | `^0.0.24` | Hybrid SQLAlchemy 2.0 ORM + Pydantic v2 data validation |
| **SQLite** | Standard / In-Memory | Relational database (file for dev, in-memory for tests) |
| **PyJWT** | `^2.10.1` | JSON Web Token encoding, decoding, and validation |
| **pwdlib[argon2]** | `^0.3.0` | State-of-the-art password and PIN hashing |
| **Poetry** | `^2.0.0` | Dependency resolution, packaging, and virtualenv management |
| **Pytest** | `^9.0.2` | Comprehensive unit and integration testing suite |
| **Pytest-Cov** | `^7.0.0` | Test coverage metrics reporting |
| **Pytest-Dotenv**| `^0.5.2` | Automatic `.env.test` loading during test runs |
| **Faker** | `^40.44.0` | Realistic mock data generation for testing and seed data |
| **Coolname** | `^4.0.0` | Bank alias slug generation |

---

## 📁 Project Structure

```text
itba_full_stack_back_fastapi/
├── pyproject.toml              # Dependencies, build metadata, and pytest configuration
├── poetry.lock                 # Locked dependency tree
├── .env                        # Local development environment configuration
├── .env.test                   # Test environment configuration
├── README.md                   # Project documentation (this file)
├── AGENTS.md                   # Operational guide for AI agents and developers
├── src/
│   ├── main.py                 # FastAPI application, lifespan, CORS, and exception handler setup
│   ├── constants/
│   │   └── constants.py        # Route prefixes, table names, JWT constants, and error messages
│   ├── db/                     # DB engine, session & seeding
│   │   ├── connection.py       # Engine creation, SessionDep, create/drop/cleanup tables
│   │   ├── init_db.py          # Production database initializer & admin bootstrapper
│   │   └── seed.py             # Development database seeder with Faker integration

│   ├── exceptions/             # Pure domain exception definitions
│   │   ├── __init__.py
│   │   └── banking_exceptions.py # BankingException, EntityNotFoundError, InsufficientFundsError, etc.
│   ├── handlers/               # Global FastAPI exception handlers
│   │   ├── __init__.py
│   │   └── exception_handlers.py # Maps domain exceptions to HTTP JSON responses
│   ├── models/                 # SQLModel tables and Pydantic schemas
│   │   ├── accounts.py         # BankAccount table & request/update models
│   │   ├── auth.py             # Token & RegisterResponse models
│   │   ├── branch_offices.py   # BranchOffice table & create models
│   │   ├── cards.py            # Card table & response/create/update models
│   │   ├── deposit.py          # DepositCreate request model
│   │   ├── homebanking.py      # Homebanking response models
│   │   ├── loans.py            # Loan table & request/update models
│   │   ├── transfers.py        # Transfer table & response/create models
│   │   ├── user_saved_aliases.py # UserSavedAlias table & response models
│   │   └── users.py            # User table & registration/profile models
│   ├── repositories/           # Data access layer
│   │   ├── __init__.py
│   │   ├── base.py             # Generic BaseRepository[T]
│   │   ├── account_repository.py
│   │   ├── alias_repository.py
│   │   ├── branch_repository.py
│   │   ├── card_repository.py
│   │   ├── loan_repository.py
│   │   ├── transfer_repository.py
│   │   └── user_repository.py
│   ├── services/               # Business logic & orchestration
│   │   ├── __init__.py
│   │   ├── account_service.py  # AccountService & AccountServiceDep
│   │   ├── alias_service.py    # AliasService & AliasServiceDep
│   │   ├── auth_service.py     # AuthService & AuthServiceDep
│   │   ├── branch_service.py   # BranchService & BranchServiceDep
│   │   ├── card_service.py     # CardService & CardServiceDep
│   │   ├── homebanking_service.py # HomebankingService & HomebankingServiceDep
│   │   ├── loan_service.py     # LoanService & LoanServiceDep
│   │   └── transfer_service.py # TransferService & TransferServiceDep
│   ├── routers/                # Presentation layer (thin controllers)
│   │   ├── routers.py          # Merges health, itbank, and auth routers under /api
│   │   └── api/
│   │       ├── health.py       # /api/health (API + DB readiness check)
│   │       ├── auth/           # /api/auth
│   │       └── itbank/         # /api/itbank
│   │           ├── public/     # /api/itbank/branch-offices
│   │           └── homebanking/# /api/itbank/homebanking/*
│   └── utils/                  # Domain utilities and dependency providers
│       ├── auth_user.py        # Token issuance, get_user, get_current_user, CurrentUserDep
│       ├── password.py         # Argon2 password hashing and verification
│       └── text_generation.py  # Alias generator, account number generator, FakerDep
└── tests/                      # Automated test suite (86 tests)
    ├── conftest.py             # Pytest fixtures: in-memory DB, test clients, faker
    ├── utils.py                # Test helper functions (user factory)
    ├── homebanking_test.py     # Dashboard integration tests
    ├── accounts/               # Account endpoint tests
    ├── alias/                  # Alias endpoint tests
    ├── auth/                   # Authentication & registration tests
    ├── branch-offices/         # Branch office endpoint tests
    ├── cards/                  # Card issuance & management tests
    ├── deposit/                # Deposit tests
    ├── health/                 # Health check endpoint tests
    ├── loans/                  # Loan lifecycle tests
    └── transfers/              # Transfer transaction tests
```

---

## 🚀 Getting Started

### Prerequisites

- **Python:** `>= 3.13` installed on your system.
- **Poetry:** `>= 2.0.0` installed. (Install via [official installer](https://python-poetry.org/docs/#installation)).

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/itba_full_stack_back_fastapi.git
   cd itba_full_stack_back_fastapi
   ```

2. **Install dependencies:**
   ```bash
   poetry install
   ```

### Environment Variables

Create a `.env` file in the root directory based on the following template (or copy `.env.example`):

```env
# Environment Mode: 'development' | 'production' | 'test'
ENVIRONMENT="development"

# Database Connection (SQLite, PostgreSQL via psycopg, etc.)
DATABASE_URL="your-sql-database-url-sqlite-postgresql-or-any"

# Opt-in database teardown on shutdown (Default: false)
# PURGE_DATABASE_ON_SHUTDOWN="false"

# JWT Authentication
AUTH_SECRET_KEY="your-jwt-secret-key-at-least-32-characters"
ALGORITHM="HS256"

# Frontend CORS Origin
ITBANK_HOMEBANKING_FRONTEND_URL="http://localhost:3000"

# Optional: Initial Production Admin Bootstrapper (used by src.db.init_db)
# INITIAL_ADMIN_USERNAME="admin"
# INITIAL_ADMIN_PASSWORD="admin_secure_password_here"
# INITIAL_ADMIN_EMAIL="admin@itbank.com"
# INITIAL_ADMIN_FULL_NAME="ITBANK Administrator"
```

> **Note:** A `.env.test` file is already included in the repository with test-specific secrets and `ENVIRONMENT="test"`, loaded automatically by `pytest-dotenv`.

### Database Lifecycle & Environments

The application dynamically manages the database lifecycle based on `ENVIRONMENT`:

| Mode | Database | Seeding | Shutdown Behavior |
| :--- | :--- | :--- | :--- |
| **Development** (`development`) | SQLite (`database_dev.db`) or custom `DATABASE_URL` | Automatically populated on startup with 3 test users via `Faker` (idempotent) | Preserved for continued development |
| **Production** (`production`) | SQLite (`database_prod.db`) or PostgreSQL (`postgresql+psycopg://...`) | Clean database (mock test data is skipped). Initialize via `src.db.init_db` | Preserved across container restarts (connection pool disposed). Purging is opt-in via `PURGE_DATABASE_ON_SHUTDOWN=true` |
| **Testing** (`test`) | In-memory SQLite (`sqlite://` with `StaticPool`) | Controlled per-test fixtures in `tests/conftest.py` | Disposed after test session |

> 💡 **Production Initialization:** For production deployments, bootstrap the initial administrator account and default branch office via:
> ```bash
> poetry run python -m src.db.init_db
> ```
> Configurable via `INITIAL_ADMIN_USERNAME`, `INITIAL_ADMIN_PASSWORD`, and `INITIAL_ADMIN_EMAIL`.

---

## 👥 Pre-Seeded Test Users (Development Mode)

When starting the development server (`ENVIRONMENT="development"`), the database is automatically seeded with 3 distinct user profiles using **Faker** for realistic Argentinian addresses, phone numbers, card details, and transfer amounts:

| User Type | Username | Password | Email | Profile Description | Included Mock Data |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin` | `admin@itbank.com` | Rich profile to showcase a fully populated UI | • **2 Accounts:** Primary Checking (`admin.itbank.main`, ~$2.8M balance) + Savings VIP (`admin.savings.vip`, ~$920k balance)<br>• **4 Cards:** Visa Debit, Mastercard Black, Amex Platinum, blocked Visa Gold<br>• **2 Active Loans:** Personal loan ($600k) & Car loan ($1.8M)<br>• **Saved Aliases:** `user.itbank.main`, plus company aliases<br>• **Transfers & Deposits:** Multiple outgoing transfers, incoming transfers, and bank deposits |
| **Standard User** | `user` | `user` | `user@itbank.com` | Counterpart receiver for peer-to-peer transfers | • **1 Account:** Primary Checking (`user.itbank.main`, ~$85k balance)<br>• **1 Card:** Visa Debit (active)<br>• **Saved Alias:** `admin.itbank.main`<br>• **Transfers:** Received transfers from `admin` and sent a transfer back |
| **Empty State** | `empty` | `empty` | `empty@itbank.com` | Zero-state profile representing a brand new registration | • **1 Account:** Primary Checking (`empty.itbank.main`, $0.00 balance)<br>• **0 Cards**, **0 Loans**, **0 Transfers**, **0 Saved Aliases** |

> 💡 **Manual Seeding:** You can also manually trigger seeding at any time via:
> ```bash
> poetry run python -m src.db.seed
> ```

---

### Running the Server

Start the development server with live reload:

```bash
poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

Or run via Python module:

```bash
poetry run python -m src.main
```

The server will be available at: `http://localhost:8000`

### Running with Docker 🐳

The container is equipped with [`docker-entrypoint.sh`](docker-entrypoint.sh) which automatically bootstraps database tables, default branch offices, and administrative/seed users before launching Uvicorn:
- In `ENVIRONMENT="production"`: runs `src.db.init_db` to ensure default branch offices and the initial admin user exist.
- In `ENVIRONMENT="development"`: runs `src.db.seed` to populate the 3 development test profiles with rich mock data.

1. **Build the Docker image:**
   ```bash
   docker build -t itbank-backend .
   ```

2. **Run the container:**
   ```bash
   docker run -d \
     --name itbank-backend \
     -p 8000:8000 \
     --env-file .env \
     itbank-backend
   ```

3. **Check container logs & health:**
   ```bash
   docker logs -f itbank-backend
   docker inspect --format='{{json .State.Health}}' itbank-backend
   ```

### Simulating Cold Starts with Docker

In local development, `docker compose up` waits for the backend healthcheck (`depends_on: condition: service_healthy`) before starting the frontend, which makes every request feel instantaneous (`0ms` cold start). To reproduce the real production behavior (Vercel frontend live immediately while a sleeping Render backend + Neon DB wake up in ~30–60s) **without modifying `Dockerfile` or `docker-compose.yml`**:

#### Option A: Zero-File Method (`--no-deps` / `stop` + Delayed Start)

Run from the root `itba-fullstack-course/` directory:

1. **Start only the database and frontend first** (bypassing `depends_on` so the frontend loads immediately while the backend is off):
   ```bash
   docker compose up -d db
   docker compose up -d --no-deps frontend
   ```
   *(If all containers are already running, simply run `docker compose stop backend`.)*

2. **Trigger a 25-second delayed backend startup and open the login page:**
   ```bash
   sleep 25 && docker compose up -d --no-deps backend
   ```
   Open `http://localhost:3000/login/iniciar-sesion` immediately (use an incognito window or clear `sessionStorage` if you opened `/` in the last 2 minutes):
   - The frontend banner transitions into **"Despertando el servidor... Xs / ~60s"** with a live progress bar and keeps the submit button disabled safely.
   - As soon as `backend` finishes starting, the next 5-second `/api/health` poll returns `200 OK`, the banner turns green (**"¡Servidor listo! Ya puedes ingresar."**), and login unlocks.

3. **Test the 90s Timeout & Retry Flow:**
   Keep the backend stopped (`docker compose stop backend`), wait 90 seconds on `/login/iniciar-sesion`, then start `backend` again and click **"Reintentar conexión"**.

4. **Test Database Reconnection (`pool_pre_ping` & `pool_recycle`):**
   While all services are running, restart PostgreSQL to simulate a dropped idle Neon connection:
   ```bash
   docker compose restart db
   ```
   Hit `GET /api/health` or log in again to verify SQLAlchemy recovers cleanly without 500 errors.

#### Option B: Separate `docker-compose.coldstart.yml` Override File

To automate a 35-second backend startup delay in a single command while leaving the happy-path `docker-compose.yml` untouched, create a separate `docker-compose.coldstart.yml` in `itba-fullstack-course/`:

```yaml
services:
  backend:
    entrypoint:
      [
        "sh",
        "-c",
        "echo 'Simulating 35s Render cold start...'; sleep 35; exec /app/docker-entrypoint.sh /app/.venv/bin/python3 -m uvicorn src.main:app --host=0.0.0.0 --port=8000",
      ]

  frontend:
    depends_on:
      backend:
        condition: service_started
```

Run it with:
```bash
docker compose -f docker-compose.yml -f docker-compose.coldstart.yml up --build
```
Your regular `docker compose up` continues to run at full speed for happy-path development.

---

## 📚 API Documentation

### Interactive Docs

FastAPI automatically generates interactive OpenAPI documentation:

- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Endpoint Overview

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| **GET** | `/api/health` | Health check verifying API & database connectivity | No |
| **POST** | `/api/auth/register` | Register user & provision primary checking account | No |
| **POST** | `/api/auth/token` | Obtain JWT access token via OAuth2 password flow | No |
| **GET** | `/api/itbank/branch-offices` | List all branch offices | No |
| **POST** | `/api/itbank/branch-offices` | Create a new branch office | No |
| **DELETE** | `/api/itbank/branch-offices/{id}` | Delete a branch office | No |
| **GET** | `/api/itbank/homebanking/` | Aggregate dashboard (profile, account, cards, transfers) | **Yes** |
| **GET** | `/api/itbank/homebanking/me` | Current authenticated user profile | **Yes** |
| **GET** | `/api/itbank/homebanking/users` | List all registered users | **Yes** |
| **GET** | `/api/itbank/homebanking/accounts/` | List user bank accounts | **Yes** |
| **GET** | `/api/itbank/homebanking/accounts/by/` | Find account by ID, number, or alias | **Yes** |
| **POST** | `/api/itbank/homebanking/accounts/` | Create secondary account | **Yes** |
| **PATCH** | `/api/itbank/homebanking/accounts/` | Partial update of account attributes | **Yes** |
| **PUT** | `/api/itbank/homebanking/accounts/` | Full update of account attributes | **Yes** |
| **DELETE** | `/api/itbank/homebanking/accounts/` | Delete account | **Yes** |
| **GET** | `/api/itbank/homebanking/transfers/` | Transfer history (sent & received) | **Yes** |
| **POST** | `/api/itbank/homebanking/transfers/` | Execute funds transfer by alias | **Yes** |
| **DELETE** | `/api/itbank/homebanking/transfers/{id}` | Delete a transfer record | **Yes** |
| **POST** | `/api/itbank/homebanking/deposit/` | Deposit funds into an account | **Yes** |
| **GET** | `/api/itbank/homebanking/cards/` | List all user cards | **Yes** |
| **GET** | `/api/itbank/homebanking/cards/{id}` | Get card details | **Yes** |
| **POST** | `/api/itbank/homebanking/cards/` | Issue card linked to bank account | **Yes** |
| **PATCH** | `/api/itbank/homebanking/cards/{id}` | Partial update card | **Yes** |
| **PUT** | `/api/itbank/homebanking/cards/{id}` | Full update card | **Yes** |
| **DELETE** | `/api/itbank/homebanking/cards/{id}` | Delete card | **Yes** |
| **GET** | `/api/itbank/homebanking/loans/` | List user loans | **Yes** |
| **GET** | `/api/itbank/homebanking/loans/{id}` | Get loan details | **Yes** |
| **POST** | `/api/itbank/homebanking/loans/` | Apply for loan & disburse funds | **Yes** |
| **PATCH** | `/api/itbank/homebanking/loans/{id}` | Partial update loan | **Yes** |
| **PUT** | `/api/itbank/homebanking/loans/{id}` | Full update loan | **Yes** |
| **DELETE** | `/api/itbank/homebanking/loans/{id}` | Delete loan & revert balance | **Yes** |
| **GET** | `/api/itbank/homebanking/alias/all` | List all user account aliases | **Yes** |
| **GET** | `/api/itbank/homebanking/alias/itbank` | Get primary ITBANK account alias | **Yes** |
| **GET** | `/api/itbank/homebanking/alias/save` | List saved beneficiary aliases | **Yes** |
| **POST** | `/api/itbank/homebanking/alias/save/{alias}` | Save alias to address book | **Yes** |

---

## 🧪 Testing & Coverage

The test suite consists of **86 automated tests** covering all endpoints, authentication logic, transfer flows, health checks, and edge cases using an in-memory SQLite database (`sqlite://` with `StaticPool`).

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with verbose output
poetry run pytest -vv

# Run with test coverage metrics
poetry run pytest --cov=src -vv
```

---

## 🤖 Developer Guide for AI Agents

For autonomous coding assistants and developers contributing to this codebase, please refer to:

👉 **[AGENTS.md](file:///home/agust613/Desktop/agus/projects/itba-fullstack-course/itba_full_stack_back_fastapi/AGENTS.md)**

It provides comprehensive technical instructions on:
- Layer contracts and dependency injection standards (`SessionDep`, `CurrentUserDep`, `FakerDep`).
- Prevention of SQL Cartesian join anti-patterns.
- Financial integrity considerations (transaction boundaries, row locking, decimal currency).
- Roadmap for upcoming architectural and security hardening phases.

---

## 👤 Author & Acknowledgments

- **Author:** Agus Torres ([@agust613](https://github.com/agust613))
- **Email:** torresagustin613@gmail.com
- **Course Context:** ITBA Full-Stack Course (Instituto Tecnológico de Buenos Aires)
