from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import FileResponse, StreamingResponse
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
import uuid
import bcrypt
import jwt
import io
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET')
JWT_ALGORITHM = os.environ.get('JWT_ALGORITHM', 'HS256')
JWT_EXPIRATION_HOURS = int(os.environ.get('JWT_EXPIRATION_HOURS', 720))

security = HTTPBearer()

# Create the main app
app = FastAPI(title="Coaching Management System")
api_router = APIRouter(prefix="/api")

# File storage directory
UPLOADS_DIR = ROOT_DIR / 'uploads'
UPLOADS_DIR.mkdir(exist_ok=True)
(UPLOADS_DIR / 'materials').mkdir(exist_ok=True)
(UPLOADS_DIR / 'receipts').mkdir(exist_ok=True)

# ======================
# MODELS
# ======================

class UserRole:
    SUPER_ADMIN = "super_admin"
    COACHING_ADMIN = "coaching_admin"
    TEACHER = "teacher"
    STUDENT = "student"
    PARENT = "parent"

class UserStatus:
    ENABLED = "enabled"
    DISABLED = "disabled"
    SUSPENDED = "suspended"

class StudentStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    LEFT = "left"

class FeeStatus:
    PAID = "paid"
    PARTIAL = "partial"
    PENDING = "pending"

class BatchStatus:
    UPCOMING = "upcoming"
    ONGOING = "ongoing"
    COMPLETED = "completed"

# Pydantic Models
class CoachingCreate(BaseModel):
    name: str
    logo: Optional[str] = None
    accentColor: str = "#2563eb"
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None

class CoachingResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    logo: Optional[str] = None
    accentColor: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    createdAt: str
    updatedAt: str

class LoginRequest(BaseModel):
    email: Optional[str] = None
    mobile: Optional[str] = None
    password: str

class LoginResponse(BaseModel):
    token: str
    user: Dict[str, Any]

class PasswordResetRequest(BaseModel):
    userId: str
    newPassword: str
    mustChangePassword: bool = True

class PasswordChangeRequest(BaseModel):
    newPassword: str

class UserCreate(BaseModel):
    coachingId: str
    name: str
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None
    role: str
    password: Optional[str] = None
    linkedStudentId: Optional[str] = None

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    name: str
    email: Optional[str] = None
    mobile: Optional[str] = None
    role: str
    status: str
    mustChangePassword: bool
    linkedStudentId: Optional[str] = None
    createdAt: str
    updatedAt: str

class StudentCreate(BaseModel):
    coachingId: str
    name: str
    email: Optional[EmailStr] = None
    mobile: str
    dateOfBirth: Optional[str] = None
    address: Optional[str] = None
    parentName: Optional[str] = None
    parentMobile: Optional[str] = None
    status: str = StudentStatus.ACTIVE
    enrollmentDate: Optional[str] = None

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None
    dateOfBirth: Optional[str] = None
    address: Optional[str] = None
    parentName: Optional[str] = None
    parentMobile: Optional[str] = None
    status: Optional[str] = None
    enrollmentDate: Optional[str] = None

class StudentResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    name: str
    email: Optional[str] = None
    mobile: str
    dateOfBirth: Optional[str] = None
    address: Optional[str] = None
    parentName: Optional[str] = None
    parentMobile: Optional[str] = None
    status: str
    enrollmentDate: Optional[str] = None
    createdAt: str
    updatedAt: str

class TeacherCreate(BaseModel):
    coachingId: str
    name: str
    email: Optional[EmailStr] = None
    mobile: str
    subject: Optional[str] = None
    qualification: Optional[str] = None
    experience: Optional[str] = None
    joiningDate: Optional[str] = None

class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None
    subject: Optional[str] = None
    qualification: Optional[str] = None
    experience: Optional[str] = None
    joiningDate: Optional[str] = None

class TeacherResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    name: str
    email: Optional[str] = None
    mobile: str
    subject: Optional[str] = None
    qualification: Optional[str] = None
    experience: Optional[str] = None
    joiningDate: Optional[str] = None
    createdAt: str
    updatedAt: str

class CourseCreate(BaseModel):
    coachingId: str
    name: str
    description: Optional[str] = None
    duration: Optional[str] = None
    fee: Optional[float] = None

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    duration: Optional[str] = None
    fee: Optional[float] = None

class CourseResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    name: str
    description: Optional[str] = None
    duration: Optional[str] = None
    fee: Optional[float] = None
    createdAt: str
    updatedAt: str

class BatchCreate(BaseModel):
    coachingId: str
    courseId: str
    name: str
    teacherId: Optional[str] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    schedule: Optional[str] = None
    status: str = BatchStatus.UPCOMING

class BatchUpdate(BaseModel):
    courseId: Optional[str] = None
    name: Optional[str] = None
    teacherId: Optional[str] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    schedule: Optional[str] = None
    status: Optional[str] = None

class BatchResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    courseId: str
    name: str
    teacherId: Optional[str] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    schedule: Optional[str] = None
    status: str
    createdAt: str
    updatedAt: str

class BatchEnrollmentCreate(BaseModel):
    batchId: str
    studentId: str

class AttendanceCreate(BaseModel):
    coachingId: str
    batchId: str
    date: str
    records: List[Dict[str, Any]]

class AttendanceResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    batchId: str
    date: str
    records: List[Dict[str, Any]]
    createdAt: str

class FeeCreate(BaseModel):
    coachingId: str
    studentId: str
    courseId: str
    totalAmount: float
    paidAmount: float = 0
    dueDate: Optional[str] = None
    installments: Optional[List[Dict[str, Any]]] = []

class FeeUpdate(BaseModel):
    totalAmount: Optional[float] = None
    paidAmount: Optional[float] = None
    dueDate: Optional[str] = None
    installments: Optional[List[Dict[str, Any]]] = None

class FeePaymentCreate(BaseModel):
    feeId: str
    amount: float
    paymentMode: str
    transactionId: Optional[str] = None
    remarks: Optional[str] = None

class FeeResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    studentId: str
    courseId: str
    totalAmount: float
    paidAmount: float
    pendingAmount: float
    status: str
    dueDate: Optional[str] = None
    installments: List[Dict[str, Any]]
    payments: List[Dict[str, Any]]
    createdAt: str
    updatedAt: str

class TestCreate(BaseModel):
    coachingId: str
    batchId: str
    name: str
    subject: Optional[str] = None
    totalMarks: float
    date: str
    description: Optional[str] = None

class TestUpdate(BaseModel):
    name: Optional[str] = None
    subject: Optional[str] = None
    totalMarks: Optional[float] = None
    date: Optional[str] = None
    description: Optional[str] = None

class TestResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    batchId: str
    name: str
    subject: Optional[str] = None
    totalMarks: float
    date: str
    description: Optional[str] = None
    createdAt: str
    updatedAt: str

class TestResultCreate(BaseModel):
    testId: str
    studentId: str
    marksObtained: float
    remarks: Optional[str] = None

class TestResultUpdate(BaseModel):
    marksObtained: Optional[float] = None
    remarks: Optional[str] = None

class AnnouncementCreate(BaseModel):
    coachingId: str
    title: str
    message: str
    priority: str = "normal"
    targetBatchIds: Optional[List[str]] = None
    isGlobal: bool = False

class AnnouncementUpdate(BaseModel):
    title: Optional[str] = None
    message: Optional[str] = None
    priority: Optional[str] = None
    targetBatchIds: Optional[List[str]] = None
    isGlobal: Optional[bool] = None

class AnnouncementResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    title: str
    message: str
    priority: str
    targetBatchIds: Optional[List[str]] = None
    isGlobal: bool
    createdAt: str
    updatedAt: str

class MaterialCreate(BaseModel):
    coachingId: str
    batchId: str
    title: str
    description: Optional[str] = None
    fileUrl: str
    fileName: str

class MaterialResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    coachingId: str
    batchId: str
    title: str
    description: Optional[str] = None
    fileUrl: str
    fileName: str
    createdAt: str
    updatedAt: str

# ======================
# AUTH HELPERS
# ======================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str, role: str, coaching_id: str) -> str:
    expiration = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    payload = {
        'user_id': user_id,
        'role': role,
        'coaching_id': coaching_id,
        'exp': expiration
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get('user_id')
        role = payload.get('role')
        coaching_id = payload.get('coaching_id')
        
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        if user.get('status') != UserStatus.ENABLED:
            raise HTTPException(status_code=403, detail="Account is disabled")
        
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def require_role(allowed_roles: List[str]):
    async def role_checker(user: dict = Depends(get_current_user)):
        if user.get('role') not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return role_checker

# ======================
# HELPER FUNCTIONS
# ======================

def calculate_fee_status(total: float, paid: float) -> str:
    if paid >= total:
        return FeeStatus.PAID
    elif paid > 0:
        return FeeStatus.PARTIAL
    return FeeStatus.PENDING

async def create_audit_log(coaching_id: str, user_id: str, action: str, entity_type: str, entity_id: str, details: str = None):
    log_entry = {
        "id": str(uuid.uuid4()),
        "coachingId": coaching_id,
        "userId": user_id,
        "action": action,
        "entityType": entity_type,
        "entityId": entity_id,
        "details": details,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    await db.auditLogs.insert_one(log_entry)

# ======================
# AUTH ROUTES
# ======================

@api_router.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    query = {}
    if request.email:
        query['email'] = request.email
    elif request.mobile:
        query['mobile'] = request.mobile
    else:
        raise HTTPException(status_code=400, detail="Email or mobile required")
    
    user = await db.users.find_one(query, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(request.password, user.get('password')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if user.get('status') != UserStatus.ENABLED:
        raise HTTPException(status_code=403, detail="Account is disabled")
    
    token = create_token(user['id'], user['role'], user.get('coachingId', ''))
    
    user_data = {k: v for k, v in user.items() if k != 'password'}
    
    return LoginResponse(token=token, user=user_data)

@api_router.post("/auth/change-password")
async def change_password(request: PasswordChangeRequest, user: dict = Depends(get_current_user)):
    hashed = hash_password(request.newPassword)
    await db.users.update_one(
        {"id": user['id']},
        {"$set": {"password": hashed, "mustChangePassword": False, "updatedAt": datetime.now(timezone.utc).isoformat()}}
    )
    
    await create_audit_log(
        user.get('coachingId', ''),
        user['id'],
        "password_changed",
        "user",
        user['id'],
        "User changed their password"
    )
    
    return {"message": "Password changed successfully"}

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    return UserResponse(**user)

# ======================
# COACHING ROUTES
# ======================

@api_router.post("/coachings", response_model=CoachingResponse)
async def create_coaching(coaching: CoachingCreate, user: dict = Depends(require_role([UserRole.SUPER_ADMIN]))):
    coaching_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    coaching_doc = {
        "id": coaching_id,
        **coaching.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.coachings.insert_one(coaching_doc)
    return CoachingResponse(**coaching_doc)

@api_router.get("/coachings", response_model=List[CoachingResponse])
async def list_coachings(user: dict = Depends(get_current_user)):
    if user['role'] == UserRole.SUPER_ADMIN:
        coachings = await db.coachings.find({}, {"_id": 0}).to_list(1000)
    else:
        coachings = await db.coachings.find({"id": user['coachingId']}, {"_id": 0}).to_list(1000)
    return [CoachingResponse(**c) for c in coachings]

@api_router.get("/coachings/{coaching_id}", response_model=CoachingResponse)
async def get_coaching(coaching_id: str, user: dict = Depends(get_current_user)):
    if user['role'] != UserRole.SUPER_ADMIN and user.get('coachingId') != coaching_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    coaching = await db.coachings.find_one({"id": coaching_id}, {"_id": 0})
    if not coaching:
        raise HTTPException(status_code=404, detail="Coaching not found")
    return CoachingResponse(**coaching)

# ======================
# USER ROUTES
# ======================

@api_router.post("/users", response_model=UserResponse)
async def create_user(user_data: UserCreate, user: dict = Depends(require_role([UserRole.SUPER_ADMIN, UserRole.COACHING_ADMIN]))):
    if user['role'] == UserRole.COACHING_ADMIN and user_data.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create users for other coachings")
    
    user_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    default_password = "Welcome@123" if not user_data.password else user_data.password
    hashed = hash_password(default_password)
    
    user_doc = {
        "id": user_id,
        **user_data.model_dump(exclude={'password'}),
        "password": hashed,
        "status": UserStatus.ENABLED,
        "mustChangePassword": True,
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.users.insert_one(user_doc)
    
    await create_audit_log(
        user_data.coachingId,
        user['id'],
        "user_created",
        "user",
        user_id,
        f"Created {user_data.role} user: {user_data.name}"
    )
    
    return UserResponse(**user_doc)

@api_router.get("/users", response_model=List[UserResponse])
async def list_users(role: Optional[str] = None, user: dict = Depends(get_current_user)):
    query = {}
    if user['role'] != UserRole.SUPER_ADMIN:
        query['coachingId'] = user['coachingId']
    if role:
        query['role'] = role
    
    users = await db.users.find(query, {"_id": 0, "password": 0}).to_list(1000)
    return [UserResponse(**u) for u in users]

@api_router.post("/users/{user_id}/reset-password")
async def reset_user_password(user_id: str, reset_data: PasswordResetRequest, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    target_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if target_user['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot reset password for users of other coachings")
    
    hashed = hash_password(reset_data.newPassword)
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"password": hashed, "mustChangePassword": reset_data.mustChangePassword, "updatedAt": datetime.now(timezone.utc).isoformat()}}
    )
    
    await create_audit_log(
        user['coachingId'],
        user['id'],
        "password_reset",
        "user",
        user_id,
        f"Admin reset password for user: {target_user['name']}"
    )
    
    return {"message": "Password reset successfully"}

@api_router.patch("/users/{user_id}/status")
async def update_user_status(user_id: str, status_data: dict, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    target_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if target_user['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot update users of other coachings")
    
    new_status = status_data.get('status')
    if new_status not in [UserStatus.ENABLED, UserStatus.DISABLED, UserStatus.SUSPENDED]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"status": new_status, "updatedAt": datetime.now(timezone.utc).isoformat()}}
    )
    
    await create_audit_log(
        user['coachingId'],
        user['id'],
        "user_status_updated",
        "user",
        user_id,
        f"Updated status to {new_status} for user: {target_user['name']}"
    )
    
    return {"message": "User status updated successfully"}

# ======================
# STUDENT ROUTES
# ======================

@api_router.post("/students", response_model=StudentResponse)
async def create_student(student: StudentCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    if student.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create students for other coachings")
    
    student_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    student_doc = {
        "id": student_id,
        **student.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.students.insert_one(student_doc)
    
    # Create parent login if parent mobile provided
    if student.parentMobile and student.parentName:
        parent_user_id = str(uuid.uuid4())
        default_password = "Parent@123"
        hashed = hash_password(default_password)
        
        parent_doc = {
            "id": parent_user_id,
            "coachingId": student.coachingId,
            "name": student.parentName,
            "mobile": student.parentMobile,
            "role": UserRole.PARENT,
            "linkedStudentId": student_id,
            "password": hashed,
            "status": UserStatus.ENABLED,
            "mustChangePassword": True,
            "createdAt": now,
            "updatedAt": now
        }
        
        await db.users.insert_one(parent_doc)
    
    await create_audit_log(
        student.coachingId,
        user['id'],
        "student_created",
        "student",
        student_id,
        f"Created student: {student.name}"
    )
    
    return StudentResponse(**student_doc)

@api_router.get("/students", response_model=List[StudentResponse])
async def list_students(
    status: Optional[str] = None,
    search: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    query = {"coachingId": user['coachingId']}
    
    if user['role'] == UserRole.PARENT:
        linked_student_id = user.get('linkedStudentId')
        if not linked_student_id:
            raise HTTPException(status_code=403, detail="No linked student found")
        query['id'] = linked_student_id
    
    if status:
        query['status'] = status
    
    if search:
        query['$or'] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"mobile": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
    
    students = await db.students.find(query, {"_id": 0}).to_list(1000)
    return [StudentResponse(**s) for s in students]

@api_router.get("/students/{student_id}", response_model=StudentResponse)
async def get_student(student_id: str, user: dict = Depends(get_current_user)):
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    if student['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if user['role'] == UserRole.PARENT:
        if user.get('linkedStudentId') != student_id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    return StudentResponse(**student)

@api_router.put("/students/{student_id}", response_model=StudentResponse)
async def update_student(student_id: str, student_update: StudentUpdate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    if student['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = student_update.model_dump(exclude_none=True)
    update_data['updatedAt'] = datetime.now(timezone.utc).isoformat()
    
    await db.students.update_one({"id": student_id}, {"$set": update_data})
    
    await create_audit_log(
        user['coachingId'],
        user['id'],
        "student_updated",
        "student",
        student_id,
        f"Updated student: {student['name']}"
    )
    
    updated = await db.students.find_one({"id": student_id}, {"_id": 0})
    return StudentResponse(**updated)

@api_router.delete("/students/{student_id}")
async def delete_student(student_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    student = await db.students.find_one({"id": student_id}, {"_id": 0})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    if student['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.students.delete_one({"id": student_id})
    
    # Delete parent user if exists
    await db.users.delete_many({"linkedStudentId": student_id})
    
    await create_audit_log(
        user['coachingId'],
        user['id'],
        "student_deleted",
        "student",
        student_id,
        f"Deleted student: {student['name']}"
    )
    
    return {"message": "Student deleted successfully"}

# ======================
# TEACHER ROUTES
# ======================

@api_router.post("/teachers", response_model=TeacherResponse)
async def create_teacher(teacher: TeacherCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    if teacher.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create teachers for other coachings")
    
    teacher_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    teacher_doc = {
        "id": teacher_id,
        **teacher.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.teachers.insert_one(teacher_doc)
    
    # Create teacher login
    user_id = str(uuid.uuid4())
    default_password = "Teacher@123"
    hashed = hash_password(default_password)
    
    user_doc = {
        "id": user_id,
        "coachingId": teacher.coachingId,
        "name": teacher.name,
        "email": teacher.email,
        "mobile": teacher.mobile,
        "role": UserRole.TEACHER,
        "password": hashed,
        "status": UserStatus.ENABLED,
        "mustChangePassword": True,
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.users.insert_one(user_doc)
    
    await create_audit_log(
        teacher.coachingId,
        user['id'],
        "teacher_created",
        "teacher",
        teacher_id,
        f"Created teacher: {teacher.name}"
    )
    
    return TeacherResponse(**teacher_doc)

@api_router.get("/teachers", response_model=List[TeacherResponse])
async def list_teachers(user: dict = Depends(get_current_user)):
    query = {"coachingId": user['coachingId']}
    teachers = await db.teachers.find(query, {"_id": 0}).to_list(1000)
    return [TeacherResponse(**t) for t in teachers]

@api_router.get("/teachers/{teacher_id}", response_model=TeacherResponse)
async def get_teacher(teacher_id: str, user: dict = Depends(get_current_user)):
    teacher = await db.teachers.find_one({"id": teacher_id}, {"_id": 0})
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    if teacher['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return TeacherResponse(**teacher)

@api_router.put("/teachers/{teacher_id}", response_model=TeacherResponse)
async def update_teacher(teacher_id: str, teacher_update: TeacherUpdate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    teacher = await db.teachers.find_one({"id": teacher_id}, {"_id": 0})
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    if teacher['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = teacher_update.model_dump(exclude_none=True)
    update_data['updatedAt'] = datetime.now(timezone.utc).isoformat()
    
    await db.teachers.update_one({"id": teacher_id}, {"$set": update_data})
    
    updated = await db.teachers.find_one({"id": teacher_id}, {"_id": 0})
    return TeacherResponse(**updated)

@api_router.delete("/teachers/{teacher_id}")
async def delete_teacher(teacher_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    teacher = await db.teachers.find_one({"id": teacher_id}, {"_id": 0})
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    if teacher['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.teachers.delete_one({"id": teacher_id})
    
    await create_audit_log(
        user['coachingId'],
        user['id'],
        "teacher_deleted",
        "teacher",
        teacher_id,
        f"Deleted teacher: {teacher['name']}"
    )
    
    return {"message": "Teacher deleted successfully"}

# ======================
# COURSE ROUTES
# ======================

@api_router.post("/courses", response_model=CourseResponse)
async def create_course(course: CourseCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    if course.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create courses for other coachings")
    
    course_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    course_doc = {
        "id": course_id,
        **course.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.courses.insert_one(course_doc)
    
    return CourseResponse(**course_doc)

@api_router.get("/courses", response_model=List[CourseResponse])
async def list_courses(user: dict = Depends(get_current_user)):
    query = {"coachingId": user['coachingId']}
    courses = await db.courses.find(query, {"_id": 0}).to_list(1000)
    return [CourseResponse(**c) for c in courses]

@api_router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course(course_id: str, user: dict = Depends(get_current_user)):
    course = await db.courses.find_one({"id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    if course['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return CourseResponse(**course)

@api_router.put("/courses/{course_id}", response_model=CourseResponse)
async def update_course(course_id: str, course_update: CourseUpdate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    course = await db.courses.find_one({"id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    if course['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = course_update.model_dump(exclude_none=True)
    update_data['updatedAt'] = datetime.now(timezone.utc).isoformat()
    
    await db.courses.update_one({"id": course_id}, {"$set": update_data})
    
    updated = await db.courses.find_one({"id": course_id}, {"_id": 0})
    return CourseResponse(**updated)

@api_router.delete("/courses/{course_id}")
async def delete_course(course_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    course = await db.courses.find_one({"id": course_id}, {"_id": 0})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    if course['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.courses.delete_one({"id": course_id})
    
    return {"message": "Course deleted successfully"}

# ======================
# BATCH ROUTES
# ======================

@api_router.post("/batches", response_model=BatchResponse)
async def create_batch(batch: BatchCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    if batch.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create batches for other coachings")
    
    batch_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    batch_doc = {
        "id": batch_id,
        **batch.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.batches.insert_one(batch_doc)
    
    return BatchResponse(**batch_doc)

@api_router.get("/batches", response_model=List[BatchResponse])
async def list_batches(courseId: Optional[str] = None, user: dict = Depends(get_current_user)):
    query = {"coachingId": user['coachingId']}
    if courseId:
        query['courseId'] = courseId
    
    batches = await db.batches.find(query, {"_id": 0}).to_list(1000)
    return [BatchResponse(**b) for b in batches]

@api_router.get("/batches/{batch_id}", response_model=BatchResponse)
async def get_batch(batch_id: str, user: dict = Depends(get_current_user)):
    batch = await db.batches.find_one({"id": batch_id}, {"_id": 0})
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    if batch['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return BatchResponse(**batch)

@api_router.put("/batches/{batch_id}", response_model=BatchResponse)
async def update_batch(batch_id: str, batch_update: BatchUpdate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    batch = await db.batches.find_one({"id": batch_id}, {"_id": 0})
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    if batch['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = batch_update.model_dump(exclude_none=True)
    update_data['updatedAt'] = datetime.now(timezone.utc).isoformat()
    
    await db.batches.update_one({"id": batch_id}, {"$set": update_data})
    
    updated = await db.batches.find_one({"id": batch_id}, {"_id": 0})
    return BatchResponse(**updated)

@api_router.delete("/batches/{batch_id}")
async def delete_batch(batch_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    batch = await db.batches.find_one({"id": batch_id}, {"_id": 0})
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    if batch['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.batches.delete_one({"id": batch_id})
    
    return {"message": "Batch deleted successfully"}

# Batch Enrollment
@api_router.post("/batches/enroll")
async def enroll_student(enrollment: BatchEnrollmentCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    batch = await db.batches.find_one({"id": enrollment.batchId}, {"_id": 0})
    if not batch or batch['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    student = await db.students.find_one({"id": enrollment.studentId}, {"_id": 0})
    if not student or student['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=404, detail="Student not found")
    
    enrollment_id = str(uuid.uuid4())
    enrollment_doc = {
        "id": enrollment_id,
        "batchId": enrollment.batchId,
        "studentId": enrollment.studentId,
        "coachingId": user['coachingId'],
        "enrolledAt": datetime.now(timezone.utc).isoformat()
    }
    
    await db.batchEnrollments.insert_one(enrollment_doc)
    
    return {"message": "Student enrolled successfully", "enrollmentId": enrollment_id}

@api_router.get("/batches/{batch_id}/students")
async def get_batch_students(batch_id: str, user: dict = Depends(get_current_user)):
    batch = await db.batches.find_one({"id": batch_id}, {"_id": 0})
    if not batch or batch['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    enrollments = await db.batchEnrollments.find({"batchId": batch_id}, {"_id": 0}).to_list(1000)
    student_ids = [e['studentId'] for e in enrollments]
    
    students = await db.students.find({"id": {"$in": student_ids}}, {"_id": 0}).to_list(1000)
    return [StudentResponse(**s) for s in students]

# ======================
# ATTENDANCE ROUTES
# ======================

@api_router.post("/attendance", response_model=AttendanceResponse)
async def mark_attendance(attendance: AttendanceCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    if attendance.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot mark attendance for other coachings")
    
    # Check if attendance already exists for this batch and date
    existing = await db.attendance.find_one({
        "batchId": attendance.batchId,
        "date": attendance.date
    }, {"_id": 0})
    
    if existing:
        # Update existing
        await db.attendance.update_one(
            {"id": existing['id']},
            {"$set": {"records": attendance.records}}
        )
        updated = await db.attendance.find_one({"id": existing['id']}, {"_id": 0})
        return AttendanceResponse(**updated)
    
    attendance_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    attendance_doc = {
        "id": attendance_id,
        **attendance.model_dump(),
        "createdAt": now
    }
    
    await db.attendance.insert_one(attendance_doc)
    return AttendanceResponse(**attendance_doc)

@api_router.get("/attendance", response_model=List[AttendanceResponse])
async def list_attendance(
    batchId: Optional[str] = None,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    query = {"coachingId": user['coachingId']}
    
    if batchId:
        query['batchId'] = batchId
    
    if startDate and endDate:
        query['date'] = {"$gte": startDate, "$lte": endDate}
    
    attendance_records = await db.attendance.find(query, {"_id": 0}).sort("date", -1).to_list(1000)
    return [AttendanceResponse(**a) for a in attendance_records]

@api_router.get("/attendance/student/{student_id}")
async def get_student_attendance(student_id: str, user: dict = Depends(get_current_user)):
    if user['role'] == UserRole.PARENT:
        if user.get('linkedStudentId') != student_id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    # Get all batches the student is enrolled in
    enrollments = await db.batchEnrollments.find({"studentId": student_id}, {"_id": 0}).to_list(1000)
    batch_ids = [e['batchId'] for e in enrollments]
    
    # Get attendance for all these batches
    attendance_records = await db.attendance.find({
        "batchId": {"$in": batch_ids},
        "coachingId": user['coachingId']
    }, {"_id": 0}).sort("date", -1).to_list(1000)
    
    # Filter records to only include this student
    filtered = []
    for record in attendance_records:
        student_record = next((r for r in record['records'] if r.get('studentId') == student_id), None)
        if student_record:
            filtered.append({
                "date": record['date'],
                "batchId": record['batchId'],
                "status": student_record.get('status'),
                "remarks": student_record.get('remarks')
            })
    
    return filtered

# ======================
# FEE ROUTES
# ======================

@api_router.post("/fees", response_model=FeeResponse)
async def create_fee(fee: FeeCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    if fee.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create fees for other coachings")
    
    fee_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    pending_amount = fee.totalAmount - fee.paidAmount
    status = calculate_fee_status(fee.totalAmount, fee.paidAmount)
    
    fee_doc = {
        "id": fee_id,
        **fee.model_dump(),
        "pendingAmount": pending_amount,
        "status": status,
        "payments": [],
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.fees.insert_one(fee_doc)
    return FeeResponse(**fee_doc)

@api_router.get("/fees", response_model=List[FeeResponse])
async def list_fees(
    studentId: Optional[str] = None,
    status: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    query = {"coachingId": user['coachingId']}
    
    if user['role'] == UserRole.PARENT:
        linked_student_id = user.get('linkedStudentId')
        if not linked_student_id:
            raise HTTPException(status_code=403, detail="No linked student found")
        query['studentId'] = linked_student_id
    elif studentId:
        query['studentId'] = studentId
    
    if status:
        query['status'] = status
    
    fees = await db.fees.find(query, {"_id": 0}).to_list(1000)
    return [FeeResponse(**f) for f in fees]

@api_router.get("/fees/{fee_id}", response_model=FeeResponse)
async def get_fee(fee_id: str, user: dict = Depends(get_current_user)):
    fee = await db.fees.find_one({"id": fee_id}, {"_id": 0})
    if not fee:
        raise HTTPException(status_code=404, detail="Fee not found")
    
    if fee['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if user['role'] == UserRole.PARENT:
        if user.get('linkedStudentId') != fee['studentId']:
            raise HTTPException(status_code=403, detail="Access denied")
    
    return FeeResponse(**fee)

@api_router.post("/fees/payment")
async def record_fee_payment(payment: FeePaymentCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    fee = await db.fees.find_one({"id": payment.feeId}, {"_id": 0})
    if not fee:
        raise HTTPException(status_code=404, detail="Fee not found")
    
    if fee['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    payment_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    payment_record = {
        "id": payment_id,
        "amount": payment.amount,
        "paymentMode": payment.paymentMode,
        "transactionId": payment.transactionId,
        "remarks": payment.remarks,
        "paymentDate": now,
        "recordedBy": user['id']
    }
    
    new_paid_amount = fee['paidAmount'] + payment.amount
    new_pending = fee['totalAmount'] - new_paid_amount
    new_status = calculate_fee_status(fee['totalAmount'], new_paid_amount)
    
    await db.fees.update_one(
        {"id": payment.feeId},
        {
            "$set": {
                "paidAmount": new_paid_amount,
                "pendingAmount": new_pending,
                "status": new_status,
                "updatedAt": now
            },
            "$push": {"payments": payment_record}
        }
    )
    
    await create_audit_log(
        fee['coachingId'],
        user['id'],
        "fee_payment_recorded",
        "fee",
        payment.feeId,
        f"Payment of ₹{payment.amount} recorded"
    )
    
    return {"message": "Payment recorded successfully", "paymentId": payment_id}

@api_router.get("/fees/receipt/{fee_id}")
async def generate_fee_receipt(fee_id: str, user: dict = Depends(get_current_user)):
    fee = await db.fees.find_one({"id": fee_id}, {"_id": 0})
    if not fee:
        raise HTTPException(status_code=404, detail="Fee not found")
    
    if fee['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    student = await db.students.find_one({"id": fee['studentId']}, {"_id": 0})
    course = await db.courses.find_one({"id": fee['courseId']}, {"_id": 0})
    coaching = await db.coachings.find_one({"id": fee['coachingId']}, {"_id": 0})
    
    # Generate PDF
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Header
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(1*inch, height - 1*inch, coaching.get('name', 'Coaching Institute'))
    
    pdf.setFont("Helvetica", 12)
    pdf.drawString(1*inch, height - 1.3*inch, "Fee Receipt")
    
    # Details
    y = height - 2*inch
    pdf.setFont("Helvetica", 11)
    pdf.drawString(1*inch, y, f"Student: {student.get('name', '')}")
    y -= 0.3*inch
    pdf.drawString(1*inch, y, f"Course: {course.get('name', '')}")
    y -= 0.3*inch
    pdf.drawString(1*inch, y, f"Total Amount: ₹{fee['totalAmount']}")
    y -= 0.3*inch
    pdf.drawString(1*inch, y, f"Paid Amount: ₹{fee['paidAmount']}")
    y -= 0.3*inch
    pdf.drawString(1*inch, y, f"Pending Amount: ₹{fee['pendingAmount']}")
    y -= 0.3*inch
    pdf.drawString(1*inch, y, f"Status: {fee['status'].upper()}")
    
    # Payments
    if fee.get('payments'):
        y -= 0.5*inch
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(1*inch, y, "Payment History:")
        y -= 0.3*inch
        pdf.setFont("Helvetica", 10)
        for pmt in fee['payments']:
            pdf.drawString(1*inch, y, f"{pmt.get('paymentDate', '')[:10]} - ₹{pmt['amount']} - {pmt.get('paymentMode', '')}")
            y -= 0.25*inch
    
    pdf.save()
    buffer.seek(0)
    
    return StreamingResponse(buffer, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=receipt_{fee_id}.pdf"
    })

# ======================
# TEST ROUTES
# ======================

@api_router.post("/tests", response_model=TestResponse)
async def create_test(test: TestCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    if test.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create tests for other coachings")
    
    test_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    test_doc = {
        "id": test_id,
        **test.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.tests.insert_one(test_doc)
    return TestResponse(**test_doc)

@api_router.get("/tests", response_model=List[TestResponse])
async def list_tests(batchId: Optional[str] = None, user: dict = Depends(get_current_user)):
    query = {"coachingId": user['coachingId']}
    if batchId:
        query['batchId'] = batchId
    
    tests = await db.tests.find(query, {"_id": 0}).sort("date", -1).to_list(1000)
    return [TestResponse(**t) for t in tests]

@api_router.get("/tests/{test_id}", response_model=TestResponse)
async def get_test(test_id: str, user: dict = Depends(get_current_user)):
    test = await db.tests.find_one({"id": test_id}, {"_id": 0})
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    if test['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return TestResponse(**test)

@api_router.put("/tests/{test_id}", response_model=TestResponse)
async def update_test(test_id: str, test_update: TestUpdate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    test = await db.tests.find_one({"id": test_id}, {"_id": 0})
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    if test['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = test_update.model_dump(exclude_none=True)
    update_data['updatedAt'] = datetime.now(timezone.utc).isoformat()
    
    await db.tests.update_one({"id": test_id}, {"$set": update_data})
    
    updated = await db.tests.find_one({"id": test_id}, {"_id": 0})
    return TestResponse(**updated)

@api_router.delete("/tests/{test_id}")
async def delete_test(test_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    test = await db.tests.find_one({"id": test_id}, {"_id": 0})
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    if test['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.tests.delete_one({"id": test_id})
    
    return {"message": "Test deleted successfully"}

# Test Results
@api_router.post("/tests/results")
async def create_test_result(result: TestResultCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    test = await db.tests.find_one({"id": result.testId}, {"_id": 0})
    if not test or test['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=404, detail="Test not found")
    
    # Check if result already exists
    existing = await db.testResults.find_one({
        "testId": result.testId,
        "studentId": result.studentId
    }, {"_id": 0})
    
    if existing:
        # Update
        await db.testResults.update_one(
            {"id": existing['id']},
            {"$set": {
                "marksObtained": result.marksObtained,
                "remarks": result.remarks,
                "percentage": (result.marksObtained / test['totalMarks']) * 100,
                "updatedAt": datetime.now(timezone.utc).isoformat()
            }}
        )
        return {"message": "Test result updated successfully", "resultId": existing['id']}
    
    result_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    result_doc = {
        "id": result_id,
        "testId": result.testId,
        "studentId": result.studentId,
        "marksObtained": result.marksObtained,
        "totalMarks": test['totalMarks'],
        "percentage": (result.marksObtained / test['totalMarks']) * 100,
        "remarks": result.remarks,
        "coachingId": user['coachingId'],
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.testResults.insert_one(result_doc)
    return {"message": "Test result recorded successfully", "resultId": result_id}

@api_router.get("/tests/{test_id}/results")
async def get_test_results(test_id: str, user: dict = Depends(get_current_user)):
    test = await db.tests.find_one({"id": test_id}, {"_id": 0})
    if not test or test['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=404, detail="Test not found")
    
    results = await db.testResults.find({"testId": test_id}, {"_id": 0}).to_list(1000)
    
    # Get student details
    for result in results:
        student = await db.students.find_one({"id": result['studentId']}, {"_id": 0})
        result['studentName'] = student.get('name', '') if student else ''
    
    # Sort by marks
    results.sort(key=lambda x: x['marksObtained'], reverse=True)
    
    # Calculate ranks
    for idx, result in enumerate(results):
        result['rank'] = idx + 1
    
    return results

@api_router.get("/tests/results/student/{student_id}")
async def get_student_test_results(student_id: str, user: dict = Depends(get_current_user)):
    if user['role'] == UserRole.PARENT:
        if user.get('linkedStudentId') != student_id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    results = await db.testResults.find({
        "studentId": student_id,
        "coachingId": user['coachingId']
    }, {"_id": 0}).to_list(1000)
    
    # Get test details
    for result in results:
        test = await db.tests.find_one({"id": result['testId']}, {"_id": 0})
        if test:
            result['testName'] = test.get('name', '')
            result['testDate'] = test.get('date', '')
            result['subject'] = test.get('subject', '')
    
    return results

# ======================
# ANNOUNCEMENT ROUTES
# ======================

@api_router.post("/announcements", response_model=AnnouncementResponse)
async def create_announcement(announcement: AnnouncementCreate, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    if announcement.coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Cannot create announcements for other coachings")
    
    announcement_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    announcement_doc = {
        "id": announcement_id,
        **announcement.model_dump(),
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.announcements.insert_one(announcement_doc)
    return AnnouncementResponse(**announcement_doc)

@api_router.get("/announcements", response_model=List[AnnouncementResponse])
async def list_announcements(user: dict = Depends(get_current_user)):
    query = {"coachingId": user['coachingId']}
    
    if user['role'] in [UserRole.STUDENT, UserRole.PARENT]:
        student_id = user['id'] if user['role'] == UserRole.STUDENT else user.get('linkedStudentId')
        
        # Get student's batches
        enrollments = await db.batchEnrollments.find({"studentId": student_id}, {"_id": 0}).to_list(1000)
        batch_ids = [e['batchId'] for e in enrollments]
        
        query['$or'] = [
            {"isGlobal": True},
            {"targetBatchIds": {"$in": batch_ids}}
        ]
    
    announcements = await db.announcements.find(query, {"_id": 0}).sort("createdAt", -1).to_list(1000)
    return [AnnouncementResponse(**a) for a in announcements]

@api_router.delete("/announcements/{announcement_id}")
async def delete_announcement(announcement_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN]))):
    announcement = await db.announcements.find_one({"id": announcement_id}, {"_id": 0})
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    
    if announcement['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.announcements.delete_one({"id": announcement_id})
    return {"message": "Announcement deleted successfully"}

# ======================
# MATERIAL ROUTES
# ======================

@api_router.post("/materials/upload")
async def upload_material(
    file: UploadFile = File(...),
    coachingId: str = Query(...),
    batchId: str = Query(...),
    title: str = Query(...),
    description: str = Query(None),
    user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))
):
    if coachingId != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Save file
    file_id = str(uuid.uuid4())
    file_extension = file.filename.split('.')[-1]
    file_name = f"{file_id}.{file_extension}"
    file_path = UPLOADS_DIR / 'materials' / file_name
    
    with open(file_path, 'wb') as f:
        content = await file.read()
        f.write(content)
    
    # Create material record
    material_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    
    material_doc = {
        "id": material_id,
        "coachingId": coachingId,
        "batchId": batchId,
        "title": title,
        "description": description,
        "fileUrl": f"/api/materials/download/{material_id}",
        "fileName": file.filename,
        "createdAt": now,
        "updatedAt": now
    }
    
    await db.materials.insert_one(material_doc)
    
    return {"message": "Material uploaded successfully", "materialId": material_id}

@api_router.get("/materials", response_model=List[MaterialResponse])
async def list_materials(batchId: Optional[str] = None, user: dict = Depends(get_current_user)):
    query = {"coachingId": user['coachingId']}
    
    if user['role'] in [UserRole.STUDENT, UserRole.PARENT]:
        student_id = user['id'] if user['role'] == UserRole.STUDENT else user.get('linkedStudentId')
        
        enrollments = await db.batchEnrollments.find({"studentId": student_id}, {"_id": 0}).to_list(1000)
        batch_ids = [e['batchId'] for e in enrollments]
        query['batchId'] = {"$in": batch_ids}
    elif batchId:
        query['batchId'] = batchId
    
    materials = await db.materials.find(query, {"_id": 0}).sort("createdAt", -1).to_list(1000)
    return [MaterialResponse(**m) for m in materials]

@api_router.get("/materials/download/{material_id}")
async def download_material(material_id: str, user: dict = Depends(get_current_user)):
    material = await db.materials.find_one({"id": material_id}, {"_id": 0})
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    
    if material['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    file_name = material['fileUrl'].split('/')[-1]
    file_path = UPLOADS_DIR / 'materials' / file_name
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path, filename=material['fileName'])

@api_router.delete("/materials/{material_id}")
async def delete_material(material_id: str, user: dict = Depends(require_role([UserRole.COACHING_ADMIN, UserRole.TEACHER]))):
    material = await db.materials.find_one({"id": material_id}, {"_id": 0})
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    
    if material['coachingId'] != user['coachingId']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    await db.materials.delete_one({"id": material_id})
    
    return {"message": "Material deleted successfully"}

# ======================
# DASHBOARD ROUTES
# ======================

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(user: dict = Depends(get_current_user)):
    stats = {}
    
    if user['role'] in [UserRole.COACHING_ADMIN, UserRole.TEACHER]:
        # Total students
        total_students = await db.students.count_documents({"coachingId": user['coachingId']})
        active_students = await db.students.count_documents({"coachingId": user['coachingId'], "status": StudentStatus.ACTIVE})
        
        # Total teachers
        total_teachers = await db.teachers.count_documents({"coachingId": user['coachingId']})
        
        # Total courses and batches
        total_courses = await db.courses.count_documents({"coachingId": user['coachingId']})
        total_batches = await db.batches.count_documents({"coachingId": user['coachingId']})
        
        # Fee stats
        fees = await db.fees.find({"coachingId": user['coachingId']}, {"_id": 0}).to_list(10000)
        total_revenue = sum(f['totalAmount'] for f in fees)
        collected_revenue = sum(f['paidAmount'] for f in fees)
        pending_revenue = sum(f['pendingAmount'] for f in fees)
        
        stats = {
            "totalStudents": total_students,
            "activeStudents": active_students,
            "totalTeachers": total_teachers,
            "totalCourses": total_courses,
            "totalBatches": total_batches,
            "totalRevenue": total_revenue,
            "collectedRevenue": collected_revenue,
            "pendingRevenue": pending_revenue
        }
    
    elif user['role'] == UserRole.PARENT:
        student_id = user.get('linkedStudentId')
        if student_id:
            # Student's attendance percentage
            enrollments = await db.batchEnrollments.find({"studentId": student_id}, {"_id": 0}).to_list(1000)
            batch_ids = [e['batchId'] for e in enrollments]
            
            attendance_records = await db.attendance.find({
                "batchId": {"$in": batch_ids},
                "coachingId": user['coachingId']
            }, {"_id": 0}).to_list(10000)
            
            total_days = 0
            present_days = 0
            for record in attendance_records:
                student_record = next((r for r in record['records'] if r.get('studentId') == student_id), None)
                if student_record:
                    total_days += 1
                    if student_record.get('status') == 'present':
                        present_days += 1
            
            attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
            
            # Fee status
            fees = await db.fees.find({"studentId": student_id}, {"_id": 0}).to_list(1000)
            total_fee = sum(f['totalAmount'] for f in fees)
            paid_fee = sum(f['paidAmount'] for f in fees)
            pending_fee = sum(f['pendingAmount'] for f in fees)
            
            stats = {
                "attendancePercentage": round(attendance_percentage, 2),
                "totalFee": total_fee,
                "paidFee": paid_fee,
                "pendingFee": pending_fee
            }
    
    return stats

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
