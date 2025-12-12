from typing import Optional
from bson.objectid import ObjectId
import bcrypt
import asyncio

class OrgService:
    def __init__(self, master_db):
        self.master_db = master_db
        # collections in master_db
        self.orgs = master_db.get_collection("organizations")
        self.users = master_db.get_collection("users")

    async def organization_exists(self, org_name: str) -> bool:
        doc = await self.orgs.find_one({"organization_name": org_name})
        return doc is not None

    async def create_organization(self, organization_name: str, admin_email: str, admin_password: str) -> bool:
        if await self.organization_exists(organization_name):
            return False
        coll_name = f"org_{organization_name}"
        # create the collection by inserting a metadata doc (can be empty)
        await self.master_db.create_collection(coll_name)
        # create admin user
        pw_hash = bcrypt.hashpw(admin_password.encode(), bcrypt.gensalt()).decode()
        user_doc = {"email": admin_email, "password_hash": pw_hash, "organization_name": organization_name}
        res = await self.users.insert_one(user_doc)
        org_doc = {
            "organization_name": organization_name,
            "collection_name": coll_name,
            "admin_user_id": res.inserted_id
        }
        await self.orgs.insert_one(org_doc)
        return True

    async def get_organization(self, organization_name: str) -> Optional[dict]:
        doc = await self.orgs.find_one({"organization_name": organization_name})
        if not doc:
            return None
        doc['_id'] = str(doc['_id'])
        doc['admin_user_id'] = str(doc['admin_user_id'])
        return doc

    async def update_organization(self, organization_name: str, new_organization_name: Optional[str]) -> bool:
        if not new_organization_name:
            return False
        if await self.organization_exists(new_organization_name):
            return False
        # fetch existing
        org = await self.orgs.find_one({"organization_name": organization_name})
        if not org:
            return False
        old_coll = org['collection_name']
        new_coll = f"org_{new_organization_name}"
        # create new collection
        await self.master_db.create_collection(new_coll)
        # migrate data: copy documents from old_coll to new_coll
        oldc = self.master_db.get_collection(old_coll)
        newc = self.master_db.get_collection(new_coll)
        async for doc in oldc.find({}):
            doc.pop('_id', None)
            await newc.insert_one(doc)
        # update master record
        await self.orgs.update_one({"_id": org["_id"]}, {"$set": {"organization_name": new_organization_name, "collection_name": new_coll}})
        # update users belonging to org
        await self.users.update_many({"organization_name": organization_name}, {"$set": {"organization_name": new_organization_name}})
        # drop old collection
        await oldc.drop()
        return True

    async def delete_organization(self, organization_name: str, admin_email: str) -> bool:
        # only allow if the admin_email matches the admin user for this org
        org = await self.orgs.find_one({"organization_name": organization_name})
        if not org:
            return False
        admin_user = await self.users.find_one({"_id": org['admin_user_id']})
        if not admin_user:
            return False
        if admin_user.get('email') != admin_email:
            return False
        # drop org collection
        coll = self.master_db.get_collection(org['collection_name'])
        await coll.drop()
        # remove entries from master
        await self.users.delete_many({"organization_name": organization_name})
        await self.orgs.delete_one({"_id": org["_id"]})
        return True
