# LogIn API — Authentication Service (JWT)

> **Purpose**: **FastAPI** service responsible for **user registration and authentication** using **JWT** (Bearer). Includes OAuth2 Password Grant flow, password hashing with **bcrypt**, SQLAlchemy repository, and **Alembic migrations**.

---

## 📦 Overview

This project exposes endpoints for:

1. **User registration** (`/auth/signup`)
2. **Login** (two options):

   * **JSON** (`/auth/signin`)
   * **OAuth2 form** (`/auth/signin-form`) — compatible with Swagger and OAuth2 clients
3. **Token refresh** (`/auth/refresh-token`) using a valid **Bearer token**

Flow diagram:

```
Client → (POST /auth/signup | /auth/signin | /auth/signin-form) → LogIn API
                                                            ↘  JWT (Bearer)
Client (Bearer) → (POST /auth/refresh-token)
```

---

## 🧭 Architecture & Folder Structure

```
login-api/
├─ .env                                     # environment variables (see example below)
├─ alembic.ini                              # Alembic config (sqlalchemy.url)
├─ alembic/                                 # migration folder
│  ├─ versions/
│  │  └─ 825345b6fce1_initial_migration.py  # creates the user table
├─ database/
│  ├─ .keep                                 # folder for SQLite file (base.db)
├─ requirements.txt
└─ src/
   └─ app/
      ├─ main.py
      ├─ config/
      │  └─ settings.py                     # pydantic-settings (SECRET_KEY, DB_URL, etc.)
      ├─ domain/
      │  ├─ models/
      |  |  ├─ database_models.py           # SQLAlchemy Base + User
      │  |  └─ models/user_schema.py        # Pydantic UserSchema
      │  └─ repository/
      │     └─ user_repository.py
      ├─ infra/
      │  ├─ repository/
      │     └─ user_repository.py           # SQLAlchemy implementation
      │  └─ routes/
      │     └─ auth.py                      # /auth routes
      └─ application/
         └─ services/
             └─ auth_service.py             # authentication and JWT rules
```

* **User model** (SQLAlchemy): `id`, `email`, `password` (`bcrypt`)
* **UserSchema** (Pydantic): `email`, `password`
* **JWT**: includes `sub` (user email) and `exp` (expiration)

---

## 🧪 Requirements

* **Python 3.11+**
* **pip**

> Optional: **uv**/**pipx** for isolated dependencies.

---

## 🔧 Environment Configuration (.env)

Create a `.env` file at the project root (or reuse the existing one) with:

```
SECRET_KEY=replace_with_a_secure_key
SECRET_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DB_URL=sqlite:///database/base.db
```

> **Note**: Alembic also uses the database URL defined in `alembic.ini` (`sqlalchemy.url`).
> **Make sure that both `DB_URL` in `.env` and `sqlalchemy.url` in `alembic.ini` point to the same database**. For local SQLite, keep `sqlite:///database/base.db`.

---

## ▶️ Running Locally

1. **Create a virtual environment and install dependencies**

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

2. **(First time only)**: **create the database** using Alembic (see section below)

3. **Run the server**

```bash
uvicorn app.main:app --reload --port 8000 --app-dir src
```

* Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)
* ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🗄️ Creating the Database (SQLite) with Alembic

> You will **not** version the `database/base.db` file. To create it locally, run the migrations already present in the `alembic/` folder.

### Step-by-step (first run)

1. **Confirm database URLs**:

   * In `.env`: `DB_URL=sqlite:///database/base.db`
   * In `alembic.ini`: `sqlalchemy.url = sqlite:///database/base.db`

2. **Run migrations up to HEAD**:

```bash
alembic upgrade head
```

This will:

* Automatically create the `database/base.db` file (if it does not exist)
* Apply the initial migration `825345b6fce1_initial_migration.py`, creating the `user` table

3. **Verify**:

* The `database/base.db` file should exist
* You can inspect it with a SQLite client (e.g., `sqlite3 database/base.db ".tables"`)

### Future schema changes

If you edit models (e.g., `User`), generate a new migration and apply:

```bash
alembic revision --autogenerate -m "feat: schema update"
alembic upgrade head
```

> Tip: make sure `target_metadata` in `env.py` points to your models’ `Base.metadata` so that `--autogenerate` works properly.

---

## 🔐 Endpoints

### 1) **POST /auth/signup** — User Registration

**Body (JSON)**

```json
{
  "email": "user@example.com",
  "password": "my_secure_password"
}
```

**200 OK (example)**

```json
{
  "message": "User created"
}
```

### 2) **POST /auth/signin** — Login via JSON

**Body (JSON)**

```json
{
  "email": "user@example.com",
  "password": "my_secure_password"
}
```

**200 OK (example)**

```json
{
  "access_token": "<jwt>",
  "token_type": "Bearer"
}
```

### 3) **POST /auth/signin-form** — Login via OAuth2 Form

Send **`application/x-www-form-urlencoded`** (standard for `OAuth2PasswordRequestForm`):

* `username`: user email
* `password`: password

**Example (curl)**

```bash
curl -X POST http://localhost:8000/auth/signin-form \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=my_secure_password"
```

**200 OK (example)**

```json
{
  "access_token": "<jwt>",
  "token_type": "Bearer"
}
```

> The `OAuth2PasswordBearer` dependency usually points to this endpoint (`tokenUrl="/auth/signin-form"`), allowing login directly via **/docs** Swagger page.

### 4) **POST /auth/refresh-token** — Refresh JWT

Send the **current Bearer token** in the `Authorization` header:

```
Authorization: Bearer <jwt>
```

**200 OK (example)**

```json
{
  "access_token": "<new_jwt>",
  "token_type": "Bearer"
}
```

---

## 🔒 Security

* Passwords are stored **hashed (bcrypt)**; never store plain-text passwords
* **JWT tokens** use `SECRET_KEY` and `HS256` algorithm by default
* `sub` claim stores the **user email**; `exp` defines expiration based on `ACCESS_TOKEN_EXPIRE_MINUTES`
* For production:

  * Use a strong **SECRET_KEY** and rotate credentials periodically
  * Enable HTTPS/TLS behind a reverse proxy (NGINX/ALB)
  * Consider managed database providers (RDS/Postgres, etc.)

---

## 🧰 Useful Commands

```bash
# Run API (hot-reload)
uvicorn app.main:app --reload --port 8000 --app-dir src

# Create/upgrade schema
alembic upgrade head

# Generate new migration (after model changes)
alembic revision --autogenerate -m "feat: ..."

# Rollback one version
alembic downgrade -1
```

---

## 🧩 Tech Stack

* **FastAPI** (web framework)
* **SQLAlchemy 2.x** (ORM)
* **Alembic** (migrations)
* **Pydantic v2** + **pydantic-settings** (validation & config)
* **python-jose** (JWT)
* **passlib[bcrypt]** (password hashing)
* **Uvicorn** (ASGI server)

---

## 🧪 Testing (suggestion)

> (Optional) Create an in-memory session fixture (SQLite `sqlite:///:memory:`) and isolate `UserRepository` and `AuthService` for unit/integration tests.

---

## 🚀 Deployment (suggestion)

* **Container**: create a multi-stage `Dockerfile` and publish to a registry
* **Managed DB**: e.g., PostgreSQL (RDS), update `DB_URL` (and `alembic.ini`)
* **Migrations**: run `alembic upgrade head` in the release job

Postgres `DB_URL` example:

```
DB_URL=postgresql+psycopg2://user:pass@host:5432/database
```

---

## 📑 License

Distributed under the **MIT License**.
