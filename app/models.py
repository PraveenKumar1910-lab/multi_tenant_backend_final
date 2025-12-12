from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class OrgCreateRequest(BaseModel):
    organization_name: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=6)

class OrgGetRequest(BaseModel):
    organization_name: str

class OrgUpdateRequest(BaseModel):
    organization_name: str
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    new_organization_name: Optional[str] = None

class OrgDeleteRequest(BaseModel):
    organization_name: str

class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str
