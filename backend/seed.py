import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from dotenv import load_dotenv
from datetime import datetime, timezone
import uuid

# Load env
load_dotenv('/app/backend/.env')

# Config
MONGO_URL = os.environ.get('MONGO_URL')
DB_NAME = os.environ.get('DB_NAME', 'municipality_db')

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

async def seed_users():
    print("Connecting to DB...")
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    users_collection = db.users
    
    # 1. Create Citizen: testuser / password123
    citizen = await users_collection.find_one({"username": "testuser"})
    if not citizen:
        print("Creating Citizen: testuser")
        await users_collection.insert_one({
            "id": str(uuid.uuid4()),
            "username": "testuser",
            "email": "testuser@example.com",
            "hashed_password": get_password_hash("password123"),
            "role": "citizen",
            "department": None,
            "team": None,
            "created_at": datetime.now(timezone.utc)
        })
    else:
        print("Citizen 'testuser' already exists.")

    # 2. Create Admin: admin@road.gov / adminpass123 (Road Dept)
    admin_road = await users_collection.find_one({"email": "admin@road.gov"})
    if not admin_road:
        print("Creating Admin: admin@road.gov (Road Dept)")
        await users_collection.insert_one({
            "id": str(uuid.uuid4()),
            "username": "road_admin",
            "email": "admin@road.gov",
            "hashed_password": get_password_hash("adminpass123"),
            "role": "admin",
            "department": "Road",
            "team": "Asphalt Team",
            "created_at": datetime.now(timezone.utc)
        })
    else:
        print("Admin 'admin@road.gov' already exists.")

    print("Seeding complete.")
    client.close()

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(seed_users())
