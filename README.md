# Multi-Tenant Organization Management Service (FastAPI + MongoDB)

This repository implements the **Backend Intern Assignment**: a multi-tenant organization management service
with dynamic collection creation in MongoDB, admin authentication (JWT), and REST APIs.

## What’s included
- FastAPI app with endpoints:
  - `POST /org/create`  — create organization (dynamic collection) and admin user
  - `GET /org/get`     — get organization metadata
  - `PUT /org/update`  — update (rename) organization (migrates data)
  - `DELETE /org/delete` — delete organization (auth required)
  - `POST /admin/login`  — admin login (returns JWT)

- MongoDB (async) using Motor
- JWT auth with PyJWT
- Password hashing with `bcrypt`
- Example `docker-compose.yml` to run app + MongoDB locally

## Quickstart (local)
1. Install dependencies:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Start MongoDB (one of):
- Run `docker-compose up -d` (recommended).
- Or run a local MongoDB and set `MONGODB_URI` accordingly.

3. Set environment variables (example):
```bash
export MONGODB_URI="mongodb://localhost:27017"
export JWT_SECRET="YOUR_SECRET_KEY"
export JWT_ALGO="HS256"
export JWT_EXP_SECONDS=3600
```

4. Run the app:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. Try the endpoints (details & example cURLs below).

## Design choices & notes
- **Master DB**: `master_db` stores `organizations` and `users`. Each organization gets a dynamic collection named `org_<organization_name>`.
- **Security**: Admin passwords are hashed with bcrypt. Auth uses JWT with `org_id` inside token.
- **Scalability**: This approach isolates org data but may create many collections; README includes trade-offs.

## Example requests

Create org:
```bash
curl -X POST http://localhost:8000/org/create -H "Content-Type: application/json" -d '{
  "organization_name": "acme",
  "email": "admin@acme.com",
  "password": "Secret123!"
}'
```

Admin login:
```bash
curl -X POST http://localhost:8000/admin/login -H "Content-Type: application/json" -d '{
  "email": "admin@acme.com",
  "password": "Secret123!"
}'
```

Protected delete (replace TOKEN):
```bash
curl -X DELETE http://localhost:8000/org/delete -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"organization_name":"acme"}'
```

## File structure
```
multi_tenant_backend/
├─ app/
│  ├─ main.py
│  ├─ config.py
│  ├─ models.py
│  ├─ routers/
│  │  ├─ org.py
│  │  └─ auth.py
│  ├─ services/
│  │  ├─ org_service.py
│  │  └─ auth_service.py
│  └─ utils/
│     └─ jwt_handler.py
├─ requirements.txt
├─ docker-compose.yml
└─ README.md
```

## Improvements & trade-offs
See `DESIGN_NOTES.md` for a concise discussion about scalability and alternatives.

