from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
import logging
from typing import List
from datetime import datetime, timezone, timedelta
import base64

# Import local modules
from models import (
    UserLogin, AdminLogin, UserRegister, UserInDB, Token,
    ComplaintCreate, ComplaintInDB, ComplaintUpdate, ComplaintAnalysisResult
)
import auth
import gemini_service

# Load env
load_dotenv('/app/backend/.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'municipality_db')]

# FastAPI App
app = FastAPI(title="Smart Municipal Complaint System")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router
api_router = APIRouter(prefix="/api")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

# --- Dependencies ---
async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = auth.decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await db.users.find_one({"username": payload.get("sub")})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserInDB(**user)

# --- Auth Routes ---

@api_router.post("/auth/register", response_model=Token)
async def register(user_in: UserRegister):
    # Check existing
    existing = await db.users.find_one({"username": user_in.username})
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    hashed_pwd = auth.get_password_hash(user_in.password)
    
    user_db = UserInDB(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_pwd,
        role=user_in.role,
        department=user_in.department,
        team=user_in.team
    )
    
    await db.users.insert_one(user_db.model_dump())
    
    access_token = auth.create_access_token(
        data={"sub": user_db.username, "role": user_db.role, "dept": user_db.department}
    )
    
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "role": user_db.role,
        "username": user_db.username,
        "department": user_db.department
    }

@api_router.post("/auth/login/citizen", response_model=Token)
async def login_citizen(creds: UserLogin):
    user = await db.users.find_one({"username": creds.username, "role": "citizen"})
    if not user or not auth.verify_password(creds.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(
        data={"sub": user["username"], "role": "citizen"}
    )
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "role": "citizen",
        "username": user["username"]
    }

@api_router.post("/auth/login/admin", response_model=Token)
async def login_admin(creds: AdminLogin):
    user = await db.users.find_one({"email": creds.email, "role": "admin"})
    if not user or not auth.verify_password(creds.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    access_token = auth.create_access_token(
        data={"sub": user["username"], "role": "admin", "dept": user["department"]}
    )
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "role": "admin",
        "username": user["username"],
        "department": user["department"]
    }

# --- Complaint Routes ---

@api_router.post("/complaints", response_model=ComplaintInDB)
async def create_complaint(
    complaint: ComplaintCreate,
    current_user: UserInDB = Depends(get_current_user)
):
    # 1. Analyze with AI
    analysis = await gemini_service.analyze_complaint(
        description=complaint.description,
        image_base64=complaint.image_base64
    )
    
    # 2. Determine Deadline based on priority
    deadline = datetime.now(timezone.utc) + timedelta(days=7) # Default
    if analysis.priority == "high":
        deadline = datetime.now(timezone.utc) + timedelta(days=2)
    elif analysis.priority == "medium":
        deadline = datetime.now(timezone.utc) + timedelta(days=5)

    # 3. Create DB Object
    db_obj = ComplaintInDB(
        user_id=current_user.id,
        username=current_user.username,
        description=complaint.description,
        location=complaint.location,
        image_url=None, # We don't really store image file in this MVP, just processing base64. 
                        # Ideally we'd upload to S3/Disk and save URL. 
                        # For now, we can just keep it null or store base64 if really needed (not recommended for Mongo)
        department=analysis.department,
        team=analysis.team,
        issue_category=analysis.issue_category,
        priority=analysis.priority,
        confidence_score=analysis.confidence_score,
        status="Submitted",
        deadline=deadline
    )
    
    # Convert to dict
    doc = db_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    doc['deadline'] = doc['deadline'].isoformat()
    
    await db.complaints.insert_one(doc)
    return db_obj

@api_router.get("/complaints", response_model=List[ComplaintInDB])
async def get_complaints(current_user: UserInDB = Depends(get_current_user)):
    query = {}
    # If citizen, show only their complaints
    if current_user.role == "citizen":
        query["user_id"] = current_user.id
    # If admin, show complaints for their department (or all if Super Admin - not implemented yet)
    elif current_user.role == "admin":
        query["department"] = current_user.department
        
    cursor = db.complaints.find(query, {"_id": 0}).sort("created_at", -1)
    complaints = await cursor.to_list(length=1000)
    
    # Deserialize datetimes
    for c in complaints:
        c['created_at'] = datetime.fromisoformat(c['created_at'])
        c['updated_at'] = datetime.fromisoformat(c['updated_at'])
        if c.get('deadline'):
             c['deadline'] = datetime.fromisoformat(c['deadline'])
             
    return complaints

@api_router.patch("/complaints/{complaint_id}", response_model=ComplaintInDB)
async def update_complaint(
    complaint_id: str,
    update_data: ComplaintUpdate,
    current_user: UserInDB = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can update complaints")
        
    update_dict = update_data.model_dump(exclude_unset=True)
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    # If status changed to "Fixed", maybe set resolved date etc.
    
    result = await db.complaints.find_one_and_update(
        {"id": complaint_id, "department": current_user.department},
        {"$set": update_dict},
        return_document=True,
        projection={"_id": 0}
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    # Deserialize
    result['created_at'] = datetime.fromisoformat(result['created_at'])
    result['updated_at'] = datetime.fromisoformat(result['updated_at'])
    if result.get('deadline'):
        result['deadline'] = datetime.fromisoformat(result['deadline'])
        
    return ComplaintInDB(**result)

# --- Chatbot Route ---
@api_router.post("/chatbot/query")
async def chatbot_query(query: dict, current_user: UserInDB = Depends(get_current_user)):
    user_message = query.get("message")
    complaint_id = query.get("complaint_id") # Optional, for status check context
    
    # Simple Rule/Button Based Logic as requested
    
    if "department" in user_message.lower():
        return {"response": "Complaints are automatically routed based on AI analysis. Categories: Road, Electrical, Sanitation, Drainage."}
    
    if "status" in user_message.lower():
        if complaint_id:
            complaint = await db.complaints.find_one({"id": complaint_id})
            if complaint:
                return {"response": f"Your complaint status is: {complaint['status']}. Assigned to: {complaint['team']}."}
            return {"response": "Complaint ID not found."}
        return {"response": "Please select a specific complaint to check its status."}
    
    if "long" in user_message.lower() or "time" in user_message.lower():
        return {"response": "Timelines depend on priority: High (2 days), Medium (5 days), Low (7 days)."}
        
    if "upload" in user_message.lower():
        return {"response": "Go to your Dashboard and click 'New Complaint'. You can upload an image and description."}
        
    return {"response": "I can help with: Departments, Status, Timelines, and How to Upload. Please select an option."}

# Mount
app.include_router(api_router)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
