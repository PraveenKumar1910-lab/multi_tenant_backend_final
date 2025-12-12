from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.models import OrgCreateRequest, OrgGetRequest, OrgUpdateRequest, OrgDeleteRequest
from app.services.org_service import OrgService
from app.utils.jwt_handler import get_current_admin

router = APIRouter()

@router.post("/create")
async def create_org(payload: OrgCreateRequest, request: Request):
    master_db = request.app.state.master_db
    svc = OrgService(master_db)
    ok = await svc.create_organization(payload.organization_name.strip(), payload.email, payload.password)
    if not ok:
        raise HTTPException(status_code=400, detail="Organization already exists")
    return {"status":"success", "organization_name": payload.organization_name}

@router.get("/get")
async def get_org(organization_name: str, request: Request):
    master_db = request.app.state.master_db
    svc = OrgService(master_db)
    org = await svc.get_organization(organization_name.strip())
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org

@router.put("/update")
async def update_org(payload: OrgUpdateRequest, request: Request, admin=Depends(get_current_admin)):
    master_db = request.app.state.master_db
    svc = OrgService(master_db)
    result = await svc.update_organization(payload.organization_name.strip(), payload.new_organization_name)
    if not result:
        raise HTTPException(status_code=400, detail="Update failed or name conflict")
    return {"status":"success", "message":"Organization updated"}

@router.delete("/delete")
async def delete_org(payload: OrgDeleteRequest, request: Request, admin=Depends(get_current_admin)):
    master_db = request.app.state.master_db
    svc = OrgService(master_db)
    ok = await svc.delete_organization(payload.organization_name.strip(), admin_email=admin.get('email'))
    if not ok:
        raise HTTPException(status_code=400, detail="Delete failed or unauthorized")
    return {"status":"success", "message":"Organization deleted"}
