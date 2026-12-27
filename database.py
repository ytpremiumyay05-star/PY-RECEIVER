from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

from config import config


class Database:
    def __init__(self):
        self.client = AsyncIOMotorClient(config.DB_URI)
        self.db = self.client[config.DB_NAME]
        self.sessions = self.db["sessions"]

    async def add_session(self, user_id, user_name, string_session, phone_number):
        """নতুন সেশন যোগ করে, ডুপ্লিকেট হলে আপডেট করে"""
        existing = await self.sessions.find_one({"phone_number": phone_number})
        data = {
            "user_id": user_id,
            "user_name": user_name,
            "string_session": string_session,
            "phone_number": phone_number,
            "date_added": datetime.utcnow(),
            "last_checked": None,
            "status": "active",
            "last_message_id": 0,
        }
        if existing:
            await self.sessions.update_one(
                {"_id": existing["_id"]}, {"$set": data}
            )
            return existing["_id"]
        res = await self.sessions.insert_one(data)
        return res.inserted_id

    async def get_all_sessions(self):
        return await self.sessions.find().sort("date_added", -1).to_list(length=None)

    async def get_session(self, session_id):
        return await self.sessions.find_one({"_id": ObjectId(session_id)})

    async def update_last_message(self, session_id, message_id):
        await self.sessions.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"last_message_id": message_id, "last_checked": datetime.utcnow()}},
        )

    async def set_status(self, session_id, status):
        await self.sessions.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"status": status, "last_checked": datetime.utcnow()}},
        )

    async def delete_session(self, user_id):
        await self.sessions.delete_many({"user_id": user_id})

    async def search_sessions(self, query):
        regex = {"$regex": query, "$options": "i"}
        return await self.sessions.find(
            {"$or": [{"phone_number": regex}, {"user_name": regex}]}
        ).to_list(length=None)

    async def get_stats(self):
        total = await self.sessions.count_documents({})
        active = await self.sessions.count_documents({"status": "active"})
        invalid = await self.sessions.count_documents({"status": "invalid"})
        dead = await self.sessions.count_documents({"status": "dead"})
        return {"total": total, "active": active, "invalid": invalid, "dead": dead}


db = Database()
