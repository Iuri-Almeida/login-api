# LogIn API — Serviço de Autenticação (JWT)

> **Objetivo**: API em **FastAPI** responsável por **cadastro e autenticação de usuários** via **JWT** (Bearer). Inclui fluxo OAuth2 (Password Grant), hashing de senha com **bcrypt**, repositório SQLAlchemy e **migrations com Alembic**.

---

## 📦 Visão geral

Este projeto expõe endpoints para:

1. **Cadastrar usuário** (`/auth/signup`)
2. **Login** (duas formas):

   * **JSON** (`/auth/signin`)
   * **OAuth2 form** (`/auth/signin-form`) — compatível com Swagger e clientes OAuth2
3. **Renovar token** (`/auth/refresh-token`), recebendo um **Bearer token** válido

Fluxo resumido:

```
Cliente → (POST /auth/signup | /auth/signin | /auth/signin-form) → LogIn API
                                                         ↘  JWT (Bearer)
Cliente (Bearer) → (POST /auth/refresh-token)
```

---

## 🧭 Arquitetura & Pastas

```
login-api/
├─ .env                                     # variáveis de ambiente (exemplo abaixo)
├─ alembic.ini                              # config do Alembic (sqlalchemy.url)
├─ alembic/                                 # diretório de migrations
│  ├─ versions/
│  │  └─ 825345b6fce1_initial_migration.py  # cria a tabela user
├─ database/
│  ├─ .keep                                 # diretório do arquivo SQLite (base.db)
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
      │     └─ user_repository.py           # Implementação com SQLAlchemy
      │  └─ routes/
      │     └─ auth.py                      # Rotas /auth
      └─ application/
         └─ services/
             └─ auth_service.py             # Regras de autenticação e JWT
```

* **Model User** (SQLAlchemy): `id`, `email`, `password` (`bcrypt`)
* **UserSchema** (Pydantic): `email`, `password`
* **JWT**: inclui `sub` (email do usuário) e `exp` (expiração)

---

## 🧪 Requisitos

* **Python 3.11+**
* **pip**

> Opcional: **uv**/**pipx** para isolar dependências.

---

## 🔧 Configuração de ambiente (.env)

Crie um arquivo `.env` na raiz do projeto (ou use o existente) com:

```
SECRET_KEY=troque_por_uma_chave_segura
SECRET_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DB_URL=sqlite:///database/base.db
```

> **Observação**: o Alembic também usa a URL do banco definida em `alembic.ini` (chave `sqlalchemy.url`). **Garanta que `DB_URL` no `.env` e `sqlalchemy.url` no `alembic.ini` apontem para o mesmo destino**. Para SQLite local, mantenha `sqlite:///database/base.db`.

---

## ▶️ Como rodar localmente

1. **Crie o ambiente e instale dependências**

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

2. **(Primeira vez)**: **crie o banco** com o Alembic (ver seção abaixo)

3. **Suba o servidor**

```bash
uvicorn app.main:app --reload --port 8000 --app-dir src
```

* Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)
* ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🗄️ Criar o banco (SQLite) com Alembic

> Você **não** versionará o arquivo `database/base.db`. Para criar esse arquivo localmente, execute as migrações já presentes na pasta `alembic/`.

### Passo a passo (primeira inicialização)

1. **Confirme as URLs de banco**:

   * Em `.env`: `DB_URL=sqlite:///database/base.db`
   * Em `alembic.ini`: `sqlalchemy.url = sqlite:///database/base.db`

2. **Execute as migrações até o HEAD**:

```bash
alembic upgrade head
```

Isso irá:

* Criar o arquivo `database/base.db` automaticamente (se não existir)
* Aplicar a migration inicial `825345b6fce1_initial_migration.py`, criando a tabela `user`

3. **Verifique**:

   * O arquivo `database/base.db` deve existir
   * Você pode inspecionar com um cliente SQLite (ex.: `sqlite3 database/base.db ".tables"`)

### Alterações futuras de schema

Caso você edite os modelos (ex.: `User`), gere uma nova migration e aplique:

```bash
alembic revision --autogenerate -m "feat: ajuste no schema"
alembic upgrade head
```

> Dica: mantenha `target_metadata` no `env.py` apontando para a `Base.metadata` dos seus modelos para que o `--autogenerate` funcione corretamente.

---

## 🔐 Endpoints

### 1) **POST /auth/signup** — Cadastro de usuário

**Body (JSON)**

```json
{
  "email": "user@example.com",
  "password": "minha_senha_forte"
}
```

**200 OK (exemplo)**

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
  "password": "minha_senha_forte"
}
```

**200 OK (exemplo)**

```json
{
  "access_token": "<jwt>",
  "token_type": "Bearer"
}
```

### 3) **POST /auth/signin-form** — Login via OAuth2 form

Envia **`application/x-www-form-urlencoded`** (padrão do `OAuth2PasswordRequestForm`):

* `username`: e-mail do usuário
* `password`: senha

**Exemplo (curl)**

```bash
curl -X POST http://localhost:8000/auth/signin-form \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=minha_senha_forte"
```

**200 OK (exemplo)**

```json
{
  "access_token": "<jwt>",
  "token_type": "Bearer"
}
```

> A dependência `OAuth2PasswordBearer` geralmente aponta para este endpoint (`tokenUrl="/auth/signin-form"`), permitindo login direto pela página **/docs** do Swagger.

### 4) **POST /auth/refresh-token** — Renovar JWT

Envie o **Bearer token** atual no header `Authorization`:

```
Authorization: Bearer <jwt>
```

**200 OK (exemplo)**

```json
{
  "access_token": "<novo_jwt>",
  "token_type": "Bearer"
}
```

---

## 🔒 Segurança

* Senhas são persistidas **com hash (bcrypt)**; nunca armazene senhas em texto puro
* Tokens **JWT** usam `SECRET_KEY` e algoritmo `HS256` por padrão
* O claim `sub` armazena o **e-mail** do usuário; `exp` define expiração conforme `ACCESS_TOKEN_EXPIRE_MINUTES`
* Em produção:

  * Use um **SECRET_KEY** forte e rotacione credenciais
  * Ative HTTPS/TLS por trás de um proxy/reverso (NGINX/ALB)
  * Considere providers gerenciados para banco (RDS/Postgres, etc.)

---

## 🧰 Comandos úteis

```bash
# Rodar API (hot-reload)
uvicorn app.main:app --reload --port 8000 --app-dir src

# Criar/atualizar schema
alembic upgrade head

# Gerar nova migration (após alterar modelos)
alembic revision --autogenerate -m "feat: ..."

# Voltar uma versão
alembic downgrade -1
```

---

## 🧩 Stack técnica

* **FastAPI** (framework web)
* **SQLAlchemy 2.x** (ORM)
* **Alembic** (migrations)
* **Pydantic v2** + **pydantic-settings** (validação e config)
* **python-jose** (JWT)
* **passlib[bcrypt]** (hash de senha)
* **Uvicorn** (ASGI server)

---

## 🧪 Testes (sugestão)

> (Se desejar adicionar) criar uma fixture de sessão em memória (SQLite `sqlite:///:memory:`) e isolar `UserRepository` e `AuthService` para testes de unidade/integrados.

---

## 🚀 Deploy (sugestão)

* **Container**: crie um `Dockerfile` multi-stage e publique em um registry
* **DB gerenciado**: ex.: PostgreSQL (RDS), atualize `DB_URL` (e `alembic.ini`)
* **Migrations**: executar `alembic upgrade head` no job de release

Exemplo de `DB_URL` para Postgres:

```
DB_URL=postgresql+psycopg2://user:pass@host:5432/database
```

---

## 📑 Licença

Distribuído sob a **MIT License**.
