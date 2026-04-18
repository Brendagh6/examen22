# Examen Técnico Backend 2 (API)

API REST para gestión de **cursos** y **categorías** con **JWT** (fase 1). Incluye filtros, Swagger, Docker (Alpine) y pipeline básico de GitLab.

## Requisitos

- Docker + Docker Compose (recomendado)
- Alternativo: Python 3.12+

## Levantar con Docker (recomendado)

1) Copia variables de entorno:

```bash
copy .env.example .env
```

2) Levanta API + PostgreSQL:

```bash
docker compose up --build
```

API: `http://localhost:8000`  
Swagger: `http://localhost:8000/docs`

## AWS (dónde van tus “accesos”)

### RDS (PostgreSQL) + SSL

En este proyecto la conexión va en **`.env`** como `DATABASE_URL` (y opcionalmente `DB_SSLMODE` / `DB_SSLROOTCERT`).

Ejemplo (RDS):

```env
DATABASE_URL=postgresql+psycopg2://postgres:TU_PASSWORD@database-2.c2noimi44dwb.us-east-1.rds.amazonaws.com:5432/postgres
DB_SSLMODE=verify-full
DB_SSLROOTCERT=./global-bundle.pem
```

Endpoint real (tu caso): `database-2.c2noimi44dwb.us-east-1.rds.amazonaws.com`

Descargar el certificado (Linux/Mac):

```bash
curl -o global-bundle.pem https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
```

En Windows PowerShell:

```powershell
Invoke-WebRequest "https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem" -OutFile "global-bundle.pem"
```

### Cognito (fase 2)

Tu ejemplo en Flask (`authlib OAuth`) corresponde a **redirigir a la UI hospedada** de Cognito. En esta API (FastAPI) lo que normalmente se hace es:

- El frontend (Amplify) hace login con Cognito y obtiene el JWT.
- La API **valida ese JWT** (firma + issuer + audience).

Para activarlo, en `.env`:

```env
AUTH_PROVIDER=cognito
COGNITO_REGION=us-east-1
COGNITO_USER_POOL_ID=us-east-1_8eo25uBDX
COGNITO_APP_CLIENT_ID=efqfibi67u091tbpbr090ldsr
```

Con lo que me compartiste ya tenemos:

- **User Pool ID**: `us-east-1_8eo25uBDX`
- **Issuer** (automático): `https://cognito-idp.us-east-1.amazonaws.com/us-east-1_8eo25uBDX`
- **JWKS**: `https://cognito-idp.us-east-1.amazonaws.com/us-east-1_8eo25uBDX/.well-known/jwks.json`

App client id (tu caso): `efqfibi67u091tbpbr090ldsr`

## Probar rápido (Postman/Swagger)

### 1) Registrar usuario

POST `/auth/register`

```json
{ "email": "admin@mail.com", "password": "123456" }
```

### 2) Login

POST `/auth/login`

```json
{ "email": "admin@mail.com", "password": "123456" }
```

Respuesta:

```json
{ "access_token": "....", "token_type": "bearer" }
```

### 3) Crear categoría (protegido)

POST `/categories` con header:

- `Authorization: Bearer <token>`

Body:

```json
{ "name": "Backend" }
```

### 4) Crear curso (protegido)

POST `/courses` con header `Authorization: Bearer <token>`

```json
{
  "title": "FastAPI desde cero",
  "description": "Curso intensivo",
  "start_date": "2026-03-01",
  "end_date": "2026-03-30",
  "category_id": 1
}
```

### 5) Listar cursos + filtros (público)

GET `/courses`  
GET `/courses?categoria=1&fecha_inicio=2026-03-01&fecha_fin=2026-03-30`

## Endpoints

- **Auth**
  - POST `/auth/register`
  - POST `/auth/login`
- **Categorías**
  - GET `/categories`
  - POST `/categories` (JWT)
- **Cursos**
  - GET `/courses` (con filtros)
  - POST `/courses` (JWT)
  - PUT `/courses/{id}` (JWT)
  - DELETE `/courses/{id}` (JWT)

## CI/CD (GitLab)

Archivo `.gitlab-ci.yml`:

- Push a `develop` → stage **dev** (mensaje simple en Alpine)
- Push a `main` → stage **prod** (mensaje simple en Alpine)

