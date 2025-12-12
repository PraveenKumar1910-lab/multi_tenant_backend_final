from fastapi import FastAPI
from app.routers import org, auth
from app.config import settings
import motor.motor_asyncio

app = FastAPI(title="Multi-Tenant Org Management")

# Mongo client
client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGODB_URI)
# Master DB
app.state.master_db = client.get_database("master_db")

app.include_router(org.router, prefix="/org", tags=["org"])
app.include_router(auth.router, prefix="/admin", tags=["admin"])

@app.get('/')
async def root():
    return {"status":"ok", "service":"multi-tenant org management"}
