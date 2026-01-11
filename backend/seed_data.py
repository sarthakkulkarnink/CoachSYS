import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone, timedelta
import uuid
import bcrypt
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

async def seed_database():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("🌱 Seeding database...")
    
    # Clear existing data
    await db.coachings.delete_many({})
    await db.users.delete_many({})
    await db.students.delete_many({})
    await db.teachers.delete_many({})
    await db.courses.delete_many({})
    await db.batches.delete_many({})
    await db.batchEnrollments.delete_many({})
    await db.attendance.delete_many({})
    await db.fees.delete_many({})
    await db.tests.delete_many({})
    await db.testResults.delete_many({})
    await db.announcements.delete_many({})
    await db.materials.delete_many({})
    await db.auditLogs.delete_many({})
    
    print("✓ Cleared existing data")
    
    # Create Super Admin
    super_admin_id = str(uuid.uuid4())
    super_admin = {
        "id": super_admin_id,
        "coachingId": "",
        "name": "Super Admin",
        "email": "admin@system.com",
        "mobile": "9999999999",
        "role": "super_admin",
        "password": hash_password("Admin@123"),
        "status": "enabled",
        "mustChangePassword": False,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(super_admin)
    print("✓ Created Super Admin (email: admin@system.com, password: Admin@123)")
    
    # Create Coaching Institute
    coaching_id = str(uuid.uuid4())
    coaching = {
        "id": coaching_id,
        "name": "Excellence Academy",
        "logo": None,
        "accentColor": "#2563eb",
        "address": "Sambhajinagar, Maharashtra, India",
        "phone": "9876543210",
        "email": "info@excellenceacademy.com",
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    await db.coachings.insert_one(coaching)
    print(f"✓ Created Coaching: {coaching['name']}")
    
    # Create Coaching Admin
    admin_id = str(uuid.uuid4())
    coaching_admin = {
        "id": admin_id,
        "coachingId": coaching_id,
        "name": "Rajesh Kumar",
        "email": "rajesh@excellenceacademy.com",
        "mobile": "9876543210",
        "role": "coaching_admin",
        "password": hash_password("Admin@123"),
        "status": "enabled",
        "mustChangePassword": False,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(coaching_admin)
    print("✓ Created Coaching Admin (email: rajesh@excellenceacademy.com, password: Admin@123)")
    
    # Create Teachers
    teachers_data = [
        {"name": "Dr. Priya Sharma", "email": "priya@excellenceacademy.com", "mobile": "9876543211", "subject": "Physics", "qualification": "PhD Physics", "experience": "10 years"},
        {"name": "Prof. Amit Deshmukh", "email": "amit@excellenceacademy.com", "mobile": "9876543212", "subject": "Mathematics", "qualification": "MSc Mathematics", "experience": "8 years"},
        {"name": "Ms. Neha Patil", "email": "neha@excellenceacademy.com", "mobile": "9876543213", "subject": "Chemistry", "qualification": "MSc Chemistry", "experience": "5 years"},
    ]
    
    teacher_ids = []
    for t_data in teachers_data:
        teacher_id = str(uuid.uuid4())
        teacher_ids.append(teacher_id)
        
        teacher_doc = {
            "id": teacher_id,
            "coachingId": coaching_id,
            **t_data,
            "joiningDate": "2023-01-15",
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.teachers.insert_one(teacher_doc)
        
        # Create teacher user
        user_id = str(uuid.uuid4())
        teacher_user = {
            "id": user_id,
            "coachingId": coaching_id,
            "name": t_data["name"],
            "email": t_data["email"],
            "mobile": t_data["mobile"],
            "role": "teacher",
            "password": hash_password("Teacher@123"),
            "status": "enabled",
            "mustChangePassword": False,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(teacher_user)
    
    print(f"✓ Created {len(teachers_data)} Teachers (password: Teacher@123)")
    
    # Create Courses
    courses_data = [
        {"name": "NEET Preparation", "description": "Complete NEET coaching for medical aspirants", "duration": "2 years", "fee": 120000},
        {"name": "JEE Main & Advanced", "description": "Engineering entrance preparation", "duration": "2 years", "fee": 150000},
        {"name": "Class 10 Tuition", "description": "Complete board exam preparation", "duration": "1 year", "fee": 40000},
        {"name": "Class 12 Science", "description": "PCM/PCB board preparation", "duration": "1 year", "fee": 50000},
    ]
    
    course_ids = []
    for c_data in courses_data:
        course_id = str(uuid.uuid4())
        course_ids.append(course_id)
        
        course_doc = {
            "id": course_id,
            "coachingId": coaching_id,
            **c_data,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.courses.insert_one(course_doc)
    
    print(f"✓ Created {len(courses_data)} Courses")
    
    # Create Batches
    batches_data = [
        {"courseId": course_ids[0], "name": "NEET Batch A (Morning)", "teacherId": teacher_ids[0], "startDate": "2024-01-15", "endDate": "2025-12-31", "schedule": "Mon-Sat 6:00 AM - 9:00 AM", "status": "ongoing"},
        {"courseId": course_ids[1], "name": "JEE Batch B (Evening)", "teacherId": teacher_ids[1], "startDate": "2024-01-15", "endDate": "2025-12-31", "schedule": "Mon-Sat 4:00 PM - 7:00 PM", "status": "ongoing"},
        {"courseId": course_ids[2], "name": "Class 10 Batch C", "teacherId": teacher_ids[2], "startDate": "2024-04-01", "endDate": "2025-03-31", "schedule": "Mon-Fri 10:00 AM - 1:00 PM", "status": "ongoing"},
    ]
    
    batch_ids = []
    for b_data in batches_data:
        batch_id = str(uuid.uuid4())
        batch_ids.append(batch_id)
        
        batch_doc = {
            "id": batch_id,
            "coachingId": coaching_id,
            **b_data,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.batches.insert_one(batch_doc)
    
    print(f"✓ Created {len(batches_data)} Batches")
    
    # Create Students
    students_data = [
        {"name": "Aarav Mehta", "email": "aarav@example.com", "mobile": "9123456781", "parentName": "Sanjay Mehta", "parentMobile": "9123456780", "dateOfBirth": "2007-05-15", "status": "active", "batchId": batch_ids[0]},
        {"name": "Priya Joshi", "email": "priya@example.com", "mobile": "9123456782", "parentName": "Ramesh Joshi", "parentMobile": "9123456783", "dateOfBirth": "2007-08-20", "status": "active", "batchId": batch_ids[0]},
        {"name": "Rohan Kulkarni", "email": "rohan@example.com", "mobile": "9123456784", "parentName": "Vijay Kulkarni", "parentMobile": "9123456785", "dateOfBirth": "2007-03-10", "status": "active", "batchId": batch_ids[1]},
        {"name": "Ananya Desai", "email": "ananya@example.com", "mobile": "9123456786", "parentName": "Prakash Desai", "parentMobile": "9123456787", "dateOfBirth": "2007-11-25", "status": "active", "batchId": batch_ids[1]},
        {"name": "Arjun Patil", "email": "arjun@example.com", "mobile": "9123456788", "parentName": "Suresh Patil", "parentMobile": "9123456789", "dateOfBirth": "2009-06-18", "status": "active", "batchId": batch_ids[2]},
        {"name": "Kavya Reddy", "email": "kavya@example.com", "mobile": "9123456790", "parentName": "Krishna Reddy", "parentMobile": "9123456791", "dateOfBirth": "2009-09-05", "status": "active", "batchId": batch_ids[2]},
    ]
    
    student_ids = []
    for s_data in students_data:
        student_id = str(uuid.uuid4())
        student_ids.append(student_id)
        
        batch_id = s_data.pop("batchId")
        
        student_doc = {
            "id": student_id,
            "coachingId": coaching_id,
            "address": "Sambhajinagar, MH",
            "enrollmentDate": "2024-01-15",
            **s_data,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.students.insert_one(student_doc)
        
        # Create parent user
        parent_id = str(uuid.uuid4())
        parent_user = {
            "id": parent_id,
            "coachingId": coaching_id,
            "name": s_data["parentName"],
            "mobile": s_data["parentMobile"],
            "role": "parent",
            "linkedStudentId": student_id,
            "password": hash_password("Parent@123"),
            "status": "enabled",
            "mustChangePassword": False,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(parent_user)
        
        # Enroll in batch
        enrollment_id = str(uuid.uuid4())
        enrollment_doc = {
            "id": enrollment_id,
            "batchId": batch_id,
            "studentId": student_id,
            "coachingId": coaching_id,
            "enrolledAt": datetime.now(timezone.utc).isoformat()
        }
        await db.batchEnrollments.insert_one(enrollment_doc)
    
    print(f"✓ Created {len(students_data)} Students with Parents (parent password: Parent@123)")
    
    # Create Fees
    for idx, student_id in enumerate(student_ids):
        fee_id = str(uuid.uuid4())
        
        # Get student's batch enrollment
        enrollment = await db.batchEnrollments.find_one({"studentId": student_id}, {"_id": 0})
        batch = await db.batches.find_one({"id": enrollment["batchId"]}, {"_id": 0})
        course = await db.courses.find_one({"id": batch["courseId"]}, {"_id": 0})
        
        total_amount = course["fee"]
        paid_amount = total_amount * 0.6 if idx % 2 == 0 else total_amount
        pending_amount = total_amount - paid_amount
        
        status = "paid" if paid_amount >= total_amount else ("partial" if paid_amount > 0 else "pending")
        
        installments = [
            {"installmentNumber": 1, "amount": total_amount * 0.5, "dueDate": "2024-01-31", "status": "paid" if paid_amount >= total_amount * 0.5 else "pending"},
            {"installmentNumber": 2, "amount": total_amount * 0.5, "dueDate": "2024-07-31", "status": "paid" if paid_amount >= total_amount else "pending"},
        ]
        
        payments = []
        if paid_amount > 0:
            payments.append({
                "id": str(uuid.uuid4()),
                "amount": paid_amount,
                "paymentMode": "Cash",
                "transactionId": None,
                "remarks": "Initial payment",
                "paymentDate": "2024-01-20T10:00:00Z",
                "recordedBy": admin_id
            })
        
        fee_doc = {
            "id": fee_id,
            "coachingId": coaching_id,
            "studentId": student_id,
            "courseId": course["id"],
            "totalAmount": total_amount,
            "paidAmount": paid_amount,
            "pendingAmount": pending_amount,
            "status": status,
            "dueDate": "2024-12-31",
            "installments": installments,
            "payments": payments,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.fees.insert_one(fee_doc)
    
    print("✓ Created Fee records")
    
    # Create Attendance (last 7 days for each batch)
    for batch_id in batch_ids[:2]:  # Only for first 2 batches
        enrollments = await db.batchEnrollments.find({"batchId": batch_id}, {"_id": 0}).to_list(100)
        
        for day_offset in range(7):
            date = (datetime.now(timezone.utc) - timedelta(days=day_offset)).strftime("%Y-%m-%d")
            
            records = []
            for enrollment in enrollments:
                records.append({
                    "studentId": enrollment["studentId"],
                    "status": "present" if day_offset % 3 != 0 else "absent",
                    "remarks": None
                })
            
            attendance_id = str(uuid.uuid4())
            attendance_doc = {
                "id": attendance_id,
                "coachingId": coaching_id,
                "batchId": batch_id,
                "date": date,
                "records": records,
                "createdAt": datetime.now(timezone.utc).isoformat()
            }
            await db.attendance.insert_one(attendance_doc)
    
    print("✓ Created Attendance records (last 7 days)")
    
    # Create Tests
    tests_data = [
        {"batchId": batch_ids[0], "name": "Physics Unit Test 1", "subject": "Physics", "totalMarks": 100, "date": "2024-12-01"},
        {"batchId": batch_ids[1], "name": "Math Monthly Test", "subject": "Mathematics", "totalMarks": 100, "date": "2024-12-05"},
    ]
    
    test_ids = []
    for t_data in tests_data:
        test_id = str(uuid.uuid4())
        test_ids.append(test_id)
        
        test_doc = {
            "id": test_id,
            "coachingId": coaching_id,
            "description": "Monthly assessment",
            **t_data,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.tests.insert_one(test_doc)
        
        # Create test results
        batch_enrollments = await db.batchEnrollments.find({"batchId": t_data["batchId"]}, {"_id": 0}).to_list(100)
        
        for enrollment in batch_enrollments:
            marks_obtained = 70 + (hash(enrollment["studentId"]) % 30)
            
            result_id = str(uuid.uuid4())
            result_doc = {
                "id": result_id,
                "testId": test_id,
                "studentId": enrollment["studentId"],
                "marksObtained": marks_obtained,
                "totalMarks": 100,
                "percentage": marks_obtained,
                "remarks": "Good performance" if marks_obtained > 80 else "Needs improvement",
                "coachingId": coaching_id,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "updatedAt": datetime.now(timezone.utc).isoformat()
            }
            await db.testResults.insert_one(result_doc)
    
    print("✓ Created Tests and Results")
    
    # Create Announcements
    announcements_data = [
        {"title": "Holiday Notice", "message": "The institute will remain closed on 26th January for Republic Day.", "priority": "high", "isGlobal": True, "targetBatchIds": None},
        {"title": "New Study Material Available", "message": "Physics chapter 5 notes are now available in the materials section.", "priority": "normal", "isGlobal": False, "targetBatchIds": [batch_ids[0]]},
        {"title": "Parent-Teacher Meeting", "message": "PTM scheduled for next Saturday at 10 AM. All parents are requested to attend.", "priority": "high", "isGlobal": True, "targetBatchIds": None},
    ]
    
    for a_data in announcements_data:
        announcement_id = str(uuid.uuid4())
        announcement_doc = {
            "id": announcement_id,
            "coachingId": coaching_id,
            **a_data,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "updatedAt": datetime.now(timezone.utc).isoformat()
        }
        await db.announcements.insert_one(announcement_doc)
    
    print("✓ Created Announcements")
    
    print("\n🎉 Database seeding completed successfully!")
    print("\n📋 Sample Login Credentials:")
    print("=" * 50)
    print("Super Admin:")
    print("  Email: admin@system.com")
    print("  Password: Admin@123")
    print("\nCoaching Admin:")
    print("  Email: rajesh@excellenceacademy.com")
    print("  Password: Admin@123")
    print("\nTeacher:")
    print("  Email: priya@excellenceacademy.com")
    print("  Password: Teacher@123")
    print("\nParent (Aarav's parent):")
    print("  Mobile: 9123456780")
    print("  Password: Parent@123")
    print("=" * 50)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
