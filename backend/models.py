from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Any
from datetime import datetime, timezone
import uuid

# --- User/Auth Models ---
class UserLogin(BaseModel):
    username: str
    password: str

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class UserRegister(BaseModel):
    username: str
    password: str
    role: str = "citizen"  # citizen, admin
    # For admins:
    department: Optional[str] = None
    team: Optional[str] = None
    email: Optional[EmailStr] = None

class UserInDB(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: Optional[str] = None
    email: Optional[str] = None
    hashed_password: str
    role: str
    department: Optional[str] = None
    team: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: Optional[str] = None
    department: Optional[str] = None

# --- Complaint Models ---
class ComplaintAnalysisResult(BaseModel):
    department: str
    team: str
    issue_category: str
    confidence_score: float
    priority: str  # low, medium, high

class ComplaintCreate(BaseModel):
    description: str
    location: Optional[str] = None
    image_base64: Optional[str] = None # For receiving image from frontend

class ComplaintInDB(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    username: str # Denormalized for easier display
    description: str
    location: Optional[str] = None
    image_url: Optional[str] = None # Path to stored image or external URL
    
    # AI Analysis Results
    department: Optional[str] = None
    team: Optional[str] = None
    issue_category: Optional[str] = None
    priority: str = "medium"
    confidence_score: float = 0.0

    status: str = "Submitted" # Submitted, Assigned, In Progress, Fixed
    deadline: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ComplaintUpdate(BaseModel):
    status: Optional[str] = None
    department: Optional[str] = None
    priority: Optional[str] = None
    deadline: Optional[datetime] = None

# --- Chatbot Models ---
class ChatMessage(BaseModel):
    role: str
    content: str
