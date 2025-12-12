import bcrypt
from app.utils.jwt_handler import create_access_token
from bson.objectid import ObjectId

class AuthService:
    def __init__(self, master_db):
        self.master_db = master_db
        self.users = master_db.get_collection("users")

    async def login_admin(self, email: str, password: str):
        user = await self.users.find_one({"email": email})
        if not user:
            return None
        stored_hash = user.get("password_hash").encode()
        if not bcrypt.checkpw(password.encode(), stored_hash):
            return None
        # successful login; create JWT containing admin id and org name
        payload = {"admin_id": str(user["_id"]), "email": user["email"], "organization_name": user.get("organization_name")}
        token = create_access_token(payload)
        return token
