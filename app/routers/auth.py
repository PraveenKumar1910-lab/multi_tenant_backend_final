from fastapi import APIRouter, Request, HTTPException, status
from app.models import AdminLoginRequest
from app.services.auth_service import AuthService

router = APIRouter()

@router.post("/login")
async def admin_login(payload: AdminLoginRequest, request: Request):
    master_db = request.app.state.master_db
    svc = AuthService(master_db)
    token = await svc.login_admin(payload.email, payload.password)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": token}
