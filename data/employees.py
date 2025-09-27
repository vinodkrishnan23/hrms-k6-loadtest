#!/usr/bin/env python3.12
"""
Multi-Processing Employee Data Generator for c6g.8xlarge
Optimized for 200,000 employees with garbage collection and referential integrity
Python 3.12.6 compatible
"""

import os
import gc
import sys
import random
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta, time
from typing import List, Dict, Any, Tuple
from faker import Faker
from pymongo import MongoClient, InsertOne, UpdateOne
import psutil
import logging
from dataclasses import dataclass

# Verify Python version for optimization features
if sys.version_info < (3, 8):
    print("❌ Python 3.8+ required. Current version:", sys.version)
    sys.exit(1)

if sys.version_info >= (3, 12):
    print("🚀 Python 3.12+ detected - Enhanced performance mode enabled!")

# --- Configuration for c6g.8xlarge (32 vCPUs, 64GB RAM) ---
MONGO_URI = "YOUR CONNECTION STRING HERE"
DB_NAME = "hrms"

# --- OPTIMIZED FOR 100,000,000 EMPLOYEES ---
NUM_EMPLOYEES = 100000000
NUM_DEPARTMENTS = 10000  # Scale departments proportionally
BATCH_SIZE = 50000       # Increased to 50K for maximum throughput
MAX_WORKERS = 50          # Use more cores for employee generation
PROFILE_WORKERS = 50      # Match profile workers to employee workers
CHUNK_SIZE = NUM_EMPLOYEES // MAX_WORKERS  # ~3.33M employees per worker

# --- Enhanced Department and Job Mappings ---
PREDEFINED_DEPARTMENTS = [
    "Technology", "Human Resources", "Finance", "Sales & Marketing",
    "Operations", "Research & Development", "Customer Support", "Legal", 
    "Quality Assurance", "Product Management", "Data Science", "DevOps",
    "Security", "Compliance", "Business Development", "Administration",
    "Training & Development", "Procurement", "Facilities", "Analytics",
    "Engineering", "Design", "Marketing", "Public Relations", "Strategy"
]

JOB_TITLES = {
    "Technology": ["Software Engineer", "Senior Developer", "Tech Lead", "Architect", "DevOps Engineer", "QA Engineer"],
    "Human Resources": ["HR Business Partner", "Recruiter", "HR Generalist", "Compensation Analyst", "HRBP Manager"],
    "Finance": ["Financial Analyst", "Senior Accountant", "Financial Controller", "Budget Analyst", "Tax Specialist"],
    "Sales & Marketing": ["Sales Executive", "Account Manager", "Digital Marketing Manager", "Brand Manager", "Growth Hacker"],
    "Operations": ["Operations Manager", "Process Analyst", "Supply Chain Specialist", "Logistics Coordinator"],
    "Research & Development": ["Research Scientist", "Product Developer", "Innovation Manager", "Lab Technician"],
    "Customer Support": ["Customer Success Manager", "Support Specialist", "Technical Writer", "Community Manager"],
    "Legal": ["Corporate Counsel", "Legal Assistant", "Compliance Officer", "Contract Specialist"],
    "Quality Assurance": ["QA Manager", "Test Automation Engineer", "Quality Analyst", "QA Lead"],
    "Product Management": ["Product Manager", "Product Owner", "UX Designer", "Product Analyst"],
    "Data Science": ["Data Scientist", "ML Engineer", "Data Analyst", "Research Engineer"],
    "DevOps": ["DevOps Engineer", "Site Reliability Engineer", "Cloud Architect", "Platform Engineer"],
    "Security": ["Security Analyst", "InfoSec Manager", "Penetration Tester", "Security Architect"],
    "Compliance": ["Compliance Manager", "Risk Analyst", "Audit Specialist", "Regulatory Affairs"],
    "Business Development": ["BD Manager", "Partnership Manager", "Strategic Analyst", "Market Research Analyst"],
    "Administration": ["Executive Assistant", "Office Manager", "Administrative Coordinator", "Receptionist"],
    "Training & Development": ["L&D Manager", "Corporate Trainer", "Instructional Designer", "Training Coordinator"],
    "Procurement": ["Procurement Manager", "Vendor Manager", "Contract Negotiator", "Supply Chain Analyst"],
    "Facilities": ["Facilities Manager", "Maintenance Coordinator", "Space Planner", "Safety Officer"],
    "Analytics": ["Business Analyst", "Data Analyst", "Reporting Specialist", "Analytics Manager"],
    "Engineering": ["Software Engineer", "Systems Engineer", "Hardware Engineer", "Network Engineer"],
    "Design": ["UX Designer", "UI Designer", "Graphic Designer", "Product Designer"],
    "Marketing": ["Marketing Manager", "Content Manager", "SEO Specialist", "Social Media Manager"],
    "Public Relations": ["PR Manager", "Communications Specialist", "Media Relations", "Brand Ambassador"],
    "Strategy": ["Strategy Consultant", "Business Strategist", "Planning Manager", "Research Director"]
}

# --- Setup Logging for Multi-Processing ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(processName)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class PerformanceStats:
    """Track performance metrics across processes."""
    process_id: int
    records_processed: int
    processing_time: float
    memory_usage_mb: float

class MemoryManager:
    """Enhanced memory management for Python 3.12."""
    
    @staticmethod
    def get_memory_usage() -> float:
        """Get current memory usage in MB."""
        try:
            process = psutil.Process(os.getpid())
            return process.memory_info().rss / (1024 * 1024)
        except:
            return 0.0
    
    @staticmethod
    def force_gc() -> float:
        """Force garbage collection and return freed memory."""
        before = MemoryManager.get_memory_usage()
        
        # Python 3.12 enhanced garbage collection
        if sys.version_info >= (3, 12):
            collected = gc.collect()
            # Use enhanced GC if available
            if hasattr(gc, 'collect_young'):
                gc.collect_young()
        else:
            collected = gc.collect()
        
        after = MemoryManager.get_memory_usage()
        freed = before - after
        
        if freed > 0:
            logger.debug(f"GC: Freed {freed:.1f}MB, collected {collected} objects")
        
        return freed
    
    @staticmethod
    def monitor_memory_threshold(threshold_mb: float = 1200):
        """Monitor memory usage and trigger GC if needed."""
        current_usage = MemoryManager.get_memory_usage()
        if current_usage > threshold_mb:
            logger.warning(f"High memory usage: {current_usage:.1f}MB, triggering GC...")
            MemoryManager.force_gc()

def create_optimized_connection():
    """Create MongoDB connection optimized for high throughput."""
    try:
        # Detect available compression libraries
        available_compressors = []
        
        # Check for zlib (always available)
        available_compressors.append('zlib')
        
        # Check for zstandard
        try:
            import zstandard
            available_compressors.append('zstd')
        except ImportError:
            pass
        
        # Check for snappy
        try:
            import snappy
            available_compressors.append('snappy')
        except ImportError:
            pass
        
        compressors = ','.join(available_compressors)
        logger.info(f"🗜️ Using compression: {compressors}")
        
        client = MongoClient(
            MONGO_URI,
            maxPoolSize=50,           # High connection pool for parallel operations
            minPoolSize=10,           # Maintain minimum connections
            retryWrites=True,         # Enable retry writes
            w='majority',             # Write concern for durability
            readPreference='primary', # Read from primary for consistency
            compressors=compressors,  # Use available compression
            connectTimeoutMS=30000,   # 30 second connection timeout
            socketTimeoutMS=60000,    # 60 second socket timeout
        )
        
        db = client[DB_NAME]
        
        # Test connection - use client.admin instead of db.admin
        client.admin.command('ping')
        logger.info("✅ MongoDB connection established successfully")
        
        return client, db
        
    except Exception as e:
        logger.error(f"❌ MongoDB connection failed: {e}")
        raise

def generate_departments_parallel() -> List[Dict]:
    """Generate departments using parallel processing for better performance."""
    logger.info(f"🏢 Generating {NUM_DEPARTMENTS:,} departments using parallel processing...")
    
    # For smaller department counts, use sequential generation
    if NUM_DEPARTMENTS <= 1000:
        return generate_departments_sequential()
    
    # Calculate optimal chunk size for parallel processing
    DEPT_WORKERS = min(10, MAX_WORKERS // 5)  # Use fewer workers for departments
    chunk_size = max(100, NUM_DEPARTMENTS // DEPT_WORKERS)
    
    dept_chunks = []
    for i in range(DEPT_WORKERS):
        start_idx = i * chunk_size
        end_idx = min(start_idx + chunk_size, NUM_DEPARTMENTS)
        if start_idx < NUM_DEPARTMENTS:
            dept_chunks.append((start_idx, end_idx, i))
    
    logger.info(f"🔄 Creating {len(dept_chunks)} department generation workers...")
    
    all_departments = []
    with ProcessPoolExecutor(max_workers=DEPT_WORKERS) as executor:
        # Submit all jobs
        futures = {
            executor.submit(generate_department_chunk, chunk): i 
            for i, chunk in enumerate(dept_chunks)
        }
        
        # Collect results as they complete
        for future in as_completed(futures):
            try:
                dept_data = future.result()
                all_departments.extend(dept_data)
                logger.info(f"📈 Department Progress: {len(all_departments):,} / {NUM_DEPARTMENTS:,} departments generated")
            except Exception as e:
                logger.error(f"❌ Department worker failed: {e}")
                raise
    
    logger.info(f"✅ Generated {len(all_departments):,} departments in parallel")
    return all_departments

def generate_department_chunk(args: Tuple[int, int, int]) -> List[Dict]:
    """Generate a chunk of departments for parallel processing."""
    start_idx, end_idx, worker_id = args
    process_id = os.getpid()
    
    logger.info(f"🏢 Dept Worker {worker_id}: Generating departments {start_idx:,} to {end_idx:,}")
    
    fake = Faker('en_US')
    Faker.seed(random.randint(1, 100000) + process_id)
    
    # Create extended department list
    department_names = PREDEFINED_DEPARTMENTS.copy()
    
    # Add more departments if needed
    if NUM_DEPARTMENTS > len(PREDEFINED_DEPARTMENTS):
        additional_needed = NUM_DEPARTMENTS - len(PREDEFINED_DEPARTMENTS)
        for i in range(additional_needed):
            dept_name = f"Department_{i+1:04d}"
            department_names.append(dept_name)
            JOB_TITLES[dept_name] = ["Specialist", "Coordinator", "Manager", "Senior Manager", "Director", "VP"]
    
    departments_data = []
    locations = ["Gurugram, Haryana", "Bangalore, Karnataka", "Mumbai, Maharashtra", 
                "Pune, Maharashtra", "Hyderabad, Telangana", "Chennai, Tamil Nadu"]
    
    for idx in range(start_idx, end_idx):
        if idx >= len(department_names):
            break
            
        name = department_names[idx]
        dept_doc = {
            "department_name": name,
            "department_code": f"DEPT{idx+1:04d}",
            "location": random.choice(locations),
            "creation_date": datetime.combine(fake.past_date(start_date="-5y"), time.min),
            "mission_statement": fake.paragraph(nb_sentences=6),
            "description": fake.paragraph(nb_sentences=3),
            "contact_info": {
                "office_phone": fake.phone_number(),
                "email_alias": f"{name.lower().replace(' ', '').replace('_', '')}@darwinbox.com",
                "extension": random.randint(1000, 9999)
            },
            "quarterly_goals": [
                {
                    "goal": fake.sentence(nb_words=8), 
                    "status": random.choice(["In Progress", "Completed", "Not Started"]),
                    "deadline": datetime.combine(fake.future_date(end_date="+1y"), time.min),
                    "priority": random.choice(["High", "Medium", "Low"])
                } for _ in range(3)
            ],
            "budget_allocated": random.randint(1_000_000, 50_000_000),
            "headcount": 0,  # Will be updated after employee generation
            "manager_employee_id": None,  # Will be updated after employee generation
            "is_active": True,
            "cost_center": f"CC{random.randint(1000, 9999)}"
        }
        departments_data.append(dept_doc)
        
        # Periodic garbage collection
        if (idx - start_idx) % 500 == 0 and idx > start_idx:
            MemoryManager.force_gc()
    
    logger.info(f"✅ Dept Worker {worker_id}: Generated {len(departments_data):,} departments")
    return departments_data

def generate_departments_sequential() -> List[Dict]:
    """Original sequential department generation - kept for smaller datasets."""
def generate_departments_sequential() -> List[Dict]:
    """Original sequential department generation - kept for smaller datasets."""
    logger.info(f"🏢 Generating {NUM_DEPARTMENTS:,} departments (Sequential)...")
    
    fake = Faker('en_US')  # Changed to English US locale
    Faker.seed(12345)  # Consistent seed for reproducible data
    
    # Create extended department list
    department_names = PREDEFINED_DEPARTMENTS.copy()
    
    # Add more departments if needed
    if NUM_DEPARTMENTS > len(PREDEFINED_DEPARTMENTS):
        additional_needed = NUM_DEPARTMENTS - len(PREDEFINED_DEPARTMENTS)
        for i in range(additional_needed):
            dept_name = f"Department_{i+1:04d}"
            department_names.append(dept_name)
            JOB_TITLES[dept_name] = ["Specialist", "Coordinator", "Manager", "Senior Manager", "Director", "VP"]
    
    # Select required number of departments
    selected_departments = random.sample(department_names, NUM_DEPARTMENTS)
    
    departments_data = []
    locations = ["Gurugram, Haryana", "Bangalore, Karnataka", "Mumbai, Maharashtra", 
                "Pune, Maharashtra", "Hyderabad, Telangana", "Chennai, Tamil Nadu"]
    
    for idx, name in enumerate(selected_departments):
        dept_doc = {
            "department_name": name,
            "department_code": f"DEPT{idx+1:04d}",
            "location": random.choice(locations),
            "creation_date": datetime.combine(fake.past_date(start_date="-5y"), time.min),
            "mission_statement": fake.paragraph(nb_sentences=6),
            "description": fake.paragraph(nb_sentences=3),
            "contact_info": {
                "office_phone": fake.phone_number(),
                "email_alias": f"{name.lower().replace(' ', '').replace('_', '')}@darwinbox.com",
                "extension": random.randint(1000, 9999)
            },
            "quarterly_goals": [
                {
                    "goal": fake.sentence(nb_words=8), 
                    "status": random.choice(["In Progress", "Completed", "Not Started"]),
                    "deadline": datetime.combine(fake.future_date(end_date="+1y"), time.min),
                    "priority": random.choice(["High", "Medium", "Low"])
                } for _ in range(3)
            ],
            "budget_allocated": random.randint(1_000_000, 50_000_000),
            "headcount": 0,  # Will be updated after employee generation
            "manager_employee_id": None,  # Will be updated after employee generation
            "is_active": True,
            "cost_center": f"CC{random.randint(1000, 9999)}"
        }
        departments_data.append(dept_doc)
        
        # Periodic garbage collection for large datasets
        if idx % 500 == 0 and idx > 0:
            MemoryManager.force_gc()
    
    logger.info(f"✅ Generated {len(departments_data):,} department documents")
    return departments_data

def generate_departments():
    """
    Wrapper function that chooses between parallel and sequential department generation.
    For large datasets, use parallel generation for better performance.
    """
    if NUM_DEPARTMENTS >= 1000:  # Use parallel for 1K+ departments
        logger.info("🚀 Using PARALLEL department generation for large dataset...")
        return generate_departments_parallel()
    else:
        logger.info("🔄 Using sequential department generation for smaller dataset...")
        return generate_departments_sequential()

# Global function for multiprocessing (avoid serialization issues)
def generate_employee_chunk(args: Tuple[int, int, List[Dict], int]) -> Tuple[List[int], PerformanceStats]:
    """Generate employee chunk for multiprocessing with direct MongoDB writes."""
    start_idx, end_idx, departments, base_employee_id = args
    process_id = os.getpid()
    start_time = datetime.now()
    
    logger.info(f"🔄 Process {process_id}: Generating employees {start_idx:,} to {end_idx:,}")
    
    # Create MongoDB connection for this worker process
    client, db = create_optimized_connection()
    
    try:
        # Initialize Faker with process-specific seed
        fake = Faker('en_US')  # Changed to English US locale
        Faker.seed(random.randint(1, 100000) + process_id)
        
        employees_data = []
        employee_ids = []
        
        # Pre-compute some values for performance
        employment_types = ["Full-time", "Contractor", "Part-time"]
        employment_weights = [80, 15, 5]
        work_locations = ["Gurugram Office", "Bangalore Office", "Mumbai Office", "Remote", "Hybrid"]
        location_weights = [25, 25, 15, 20, 15]
        relationships = ["Spouse", "Parent", "Sibling", "Friend", "Relative"]
        cities = ["Gurugram", "Bangalore", "Mumbai", "Pune", "Hyderabad", "Chennai"]
        states = ["Haryana", "Karnataka", "Maharashtra", "Telangana", "Tamil Nadu"]
        
        batch_count = 0
        total_inserted = 0
        
        for i in range(start_idx, end_idx):
            employee_id = base_employee_id + i
            
            # Assign to random department
            assigned_dept = random.choice(departments)
            dept_name = assigned_dept["department_name"]
            
            # Generate employee record
            employee = {
                "employee_id": employee_id,
                "employee_code": f"EMP{employee_id}",
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": f"emp{employee_id}@darwinbox.com",  # Ensure unique emails
                "phone_number": fake.phone_number(),
                "job_title": random.choice(JOB_TITLES.get(dept_name, ["Associate"])),
                "job_description": fake.paragraph(nb_sentences=3),
                "department_id": assigned_dept["_id"],
                "manager_employee_id": None,  # Will be assigned later
                "hire_date": datetime.combine(fake.past_date(start_date="-10y"), time.min),
                "salary_inr": random.randint(400_000, 8_000_000),
                "employment_type": random.choices(employment_types, weights=employment_weights, k=1)[0],
                "work_location": random.choices(work_locations, weights=location_weights, k=1)[0],
                "is_active": random.choices([True, False], weights=[95, 5], k=1)[0],
                "emergency_contact": {
                    "name": fake.name(),
                    "relationship": random.choice(relationships),
                    "phone": fake.phone_number(),
                    "email": fake.email()
                },
                "full_address": {
                    "street": fake.street_address(),
                    "city": random.choice(cities),
                    "state": random.choice(states),
                    "pincode": fake.postcode(),
                    "country": "India"
                },
                "performance_rating": random.choices([1, 2, 3, 4, 5], weights=[2, 8, 25, 45, 20], k=1)[0],
                "last_promotion_date": datetime.combine(fake.past_date(start_date="-3y"), time.min),
                "joining_bonus": random.randint(0, 200_000),
                "benefits": {
                    "health_insurance": True,
                    "dental_insurance": random.choice([True, False]),
                    "life_insurance": True,
                    "retirement_plan": random.choice([True, False]),
                    "flexible_hours": random.choice([True, False])
                },
                "skills": [fake.word() for _ in range(random.randint(5, 12))],
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            employees_data.append(employee)
            employee_ids.append(employee_id)
            
            # Write to MongoDB in batches for better performance
            if len(employees_data) >= BATCH_SIZE:
                batch_start = datetime.now()
                operations = [InsertOne(doc) for doc in employees_data]
                result = db.employees.bulk_write(operations, ordered=False)
                batch_duration = (datetime.now() - batch_start).total_seconds()
                
                batch_count += 1
                batch_inserted = result.inserted_count
                total_inserted += batch_inserted
                
                logger.info(f"🔄 Process {process_id} batch {batch_count}: {batch_inserted:,} employees in {batch_duration:.2f}s "
                           f"({batch_inserted/batch_duration:.0f} docs/sec)")
                
                # Clear batch and trigger GC
                employees_data.clear()
                MemoryManager.force_gc()
            
            # Memory management - monitor every 5000 records for 100M scale
            if i % 5000 == 0 and i > start_idx:
                MemoryManager.monitor_memory_threshold(800)  # Lower threshold for 100M scale
        
        # Insert remaining employees
        if employees_data:
            batch_start = datetime.now()
            operations = [InsertOne(doc) for doc in employees_data]
            result = db.employees.bulk_write(operations, ordered=False)
            batch_duration = (datetime.now() - batch_start).total_seconds()
            
            batch_count += 1
            batch_inserted = result.inserted_count
            total_inserted += batch_inserted
            
            logger.info(f"🔄 Process {process_id} final batch {batch_count}: {batch_inserted:,} employees in {batch_duration:.2f}s")
            
        # Final garbage collection
        MemoryManager.force_gc()
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        stats = PerformanceStats(
            process_id=process_id,
            records_processed=total_inserted,
            processing_time=processing_time,
            memory_usage_mb=MemoryManager.get_memory_usage()
        )
        
        logger.info(f"✅ Process {process_id}: Generated and inserted {total_inserted:,} employees in {processing_time:.2f}s "
                   f"({total_inserted/processing_time:.0f} docs/sec)")
        
        return employee_ids, stats
        
    finally:
        try:
            client.close()
        except:
            pass

# Global function for multiprocessing profiles
def generate_large_profile_chunk(args: Tuple[List[int], int]) -> Tuple[int, PerformanceStats]:
    """Generate large profiles chunk for multiprocessing with direct MongoDB writes."""
    employee_ids, worker_id = args
    process_id = os.getpid()
    start_time = datetime.now()
    
    logger.info(f"📋 Profile Worker {worker_id}: Generating {len(employee_ids):,} large profiles")
    
    # Create MongoDB connection for this worker process
    client, db = create_optimized_connection()
    
    try:
        fake = Faker('en_US')  # Changed to English US locale
        Faker.seed(random.randint(1, 100000) + process_id)
        
        profiles_data = []
    
        
        # Pre-compute some data for performance
        project_roles = ["Lead", "Developer", "Tester", "Analyst", "Coordinator", "Manager", "Architect"]
        technologies = ["Python", "Java", "JavaScript", "React", "Node.js", "MongoDB", "PostgreSQL", 
                       "AWS", "Docker", "Kubernetes", "Jenkins", "Git", "Agile", "Scrum"]
        course_providers = ["Coursera", "Udemy", "LinkedIn Learning", "Pluralsight", "edX"]
        
        batch_count = 0
        total_inserted = 0
        
        for idx, employee_id in enumerate(employee_ids):
            # Generate optimized project history (25 projects for 100M scale)
            project_history = []
            for _ in range(75):  # Reduced from 75 to maintain performance
                start_dt = datetime.combine(fake.past_date(start_date="-4y"), time.min)
                end_dt = start_dt + timedelta(days=random.randint(30, 365))
                
                project_history.append({
                    "project_name": fake.bs().title(),
                    "project_code": f"PRJ-{random.randint(1000, 9999)}",
                    "role": random.choice(project_roles),
                    "start_date": start_dt,
                    "end_date": end_dt,
                    "manager_feedback": fake.paragraph(nb_sentences=1),  # Reduced complexity
                    "team_members": [fake.name() for _ in range(random.randint(2, 5))],  # Smaller teams
                    "technologies_used": random.choices(technologies, k=random.randint(2, 5)),  # Fewer techs
                    "project_status": random.choice(["Completed", "In Progress", "On Hold"]),
                    "budget": random.randint(100_000, 10_000_000),
                    "client": fake.company(),
                    "achievements": [fake.sentence() for _ in range(random.randint(1, 2))]  # Fewer achievements
                })
            
            # Generate comprehensive profile
            profile = {
                "employee_id": employee_id,
                "bio": fake.paragraph(nb_sentences=10),
                "skills": random.choices(technologies + [fake.word() for _ in range(20)], k=random.randint(15, 25)),
                "certifications": [
                    {
                        "name": fake.bs().title(),
                        "issuing_authority": fake.company(),
                        "issue_date": datetime.combine(fake.past_date(start_date="-5y"), time.min),
                        "expiry_date": datetime.combine(fake.future_date(end_date="+3y"), time.min),
                        "credential_id": fake.uuid4(),
                        "verification_url": fake.url()
                    } for _ in range(random.randint(3, 8))
                ],
                "education": [
                    {
                        "degree": random.choice(["B.Tech", "B.Sc", "BCA", "BE", "B.Com"]),
                        "university": fake.company() + " University",
                        "year": random.randint(2010, 2018),
                        "grade": random.choice(["A", "B+", "B", "C+"]),
                        "specialization": fake.bs(),
                        "cgpa": round(random.uniform(6.5, 9.5), 2)
                    },
                    {
                        "degree": random.choice(["M.Tech", "MBA", "M.Sc", "ME", "M.Com"]),
                        "university": fake.company() + " Institute",
                        "year": random.randint(2018, 2022),
                        "grade": random.choice(["A", "B+", "B"]),
                        "specialization": fake.bs(),
                        "cgpa": round(random.uniform(7.0, 9.8), 2)
                    }
                ],
                "project_history": project_history,
                "training_records": [
                    {
                        "course_name": fake.bs().title(),
                        "provider": random.choice(course_providers),
                        "completion_date": datetime.combine(fake.past_date(start_date="-2y"), time.min),
                        "certificate_id": fake.uuid4(),
                        "score": random.randint(75, 100),
                        "duration_hours": random.randint(10, 80),
                        "category": random.choice(["Technical", "Leadership", "Communication", "Domain"])
                    } for _ in range(random.randint(5, 12))  # Reduced from 8-20 to 5-12
                ],
                "performance_reviews": [
                    {
                        "review_period": f"Q{i+1} 2024",
                        "rating": random.randint(3, 5),
                        "reviewer": fake.name(),
                        "comments": fake.paragraph(nb_sentences=3),
                        "goals_met": random.randint(70, 100),
                        "areas_of_improvement": [fake.sentence() for _ in range(2)],
                        "strengths": [fake.sentence() for _ in range(3)]
                    } for i in range(4)
                ],
                "leave_history": [
                    {
                        "leave_type": random.choice(["Annual", "Sick", "Personal", "Maternity", "Emergency"]),
                        "start_date": datetime.combine(fake.past_date(start_date="-2y"), time.min),
                        "end_date": datetime.combine(fake.past_date(start_date="-2y"), time.min) + timedelta(days=random.randint(1, 15)),
                        "status": "Approved",
                        "reason": fake.sentence(),
                        "approver": fake.name()
                    } for _ in range(random.randint(3, 12))
                ],
                "awards_recognition": [
                    {
                        "award_name": fake.bs().title(),
                        "date_received": datetime.combine(fake.past_date(start_date="-3y"), time.min),
                        "description": fake.paragraph(nb_sentences=2),
                        "category": random.choice(["Performance", "Innovation", "Leadership", "Team Player"])
                    } for _ in range(random.randint(0, 4))
                ],
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            profiles_data.append(profile)
            
            # Write to MongoDB in batches for better performance
            if len(profiles_data) >= BATCH_SIZE:
                batch_start = datetime.now()
                operations = [InsertOne(doc) for doc in profiles_data]
                result = db.profiles_large.bulk_write(operations, ordered=False)
                batch_duration = (datetime.now() - batch_start).total_seconds()
                
                batch_count += 1
                batch_inserted = result.inserted_count
                total_inserted += batch_inserted
                
                logger.info(f"📋 Profile Worker {worker_id} batch {batch_count}: {batch_inserted:,} profiles in {batch_duration:.2f}s "
                           f"({batch_inserted/batch_duration:.0f} docs/sec)")
                
                # Clear batch and trigger GC
                profiles_data.clear()
                MemoryManager.force_gc()
            
            # Memory management - monitor every 2500 records for 100M scale
            if idx % 2500 == 0 and idx > 0:
                MemoryManager.monitor_memory_threshold(800)
        
        # Insert remaining profiles
        if profiles_data:
            batch_start = datetime.now()
            operations = [InsertOne(doc) for doc in profiles_data]
            result = db.profiles_large.bulk_write(operations, ordered=False)
            batch_duration = (datetime.now() - batch_start).total_seconds()
            
            batch_count += 1
            batch_inserted = result.inserted_count
            total_inserted += batch_inserted
            
            logger.info(f"📋 Profile Worker {worker_id} final batch {batch_count}: {batch_inserted:,} profiles in {batch_duration:.2f}s")
        
        # Final cleanup
        MemoryManager.force_gc()
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        stats = PerformanceStats(
            process_id=process_id,
            records_processed=total_inserted,
            processing_time=processing_time,
            memory_usage_mb=MemoryManager.get_memory_usage()
        )
        
        logger.info(f"✅ Profile Worker {worker_id}: Generated and inserted {total_inserted:,} profiles in {processing_time:.2f}s "
                   f"({total_inserted/processing_time:.0f} docs/sec)")
        
        return total_inserted, stats
        
    finally:
        try:
            client.close()
        except:
            pass

def bulk_insert_optimized(collection, documents: List[Dict], collection_name: str):
    """Bulk insert optimized for high throughput."""
    total_docs = len(documents)
    inserted_count = 0
    
    # Insert in optimized batches
    for i in range(0, total_docs, BATCH_SIZE):
        batch = documents[i:i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        
        try:
            start_time = datetime.now()
            
            # Use bulk_write with InsertOne for better performance
            operations = [InsertOne(doc) for doc in batch]
            result = collection.bulk_write(operations, ordered=False)
            
            duration = (datetime.now() - start_time).total_seconds()
            batch_inserted = result.inserted_count
            inserted_count += batch_inserted
            
            logger.info(f"✅ {collection_name} batch {batch_num}: {batch_inserted:,} docs in {duration:.2f}s "
                       f"({batch_inserted/duration:.0f} docs/sec)")
            
        except Exception as e:
            logger.error(f"❌ {collection_name} batch {batch_num} failed: {e}")
            raise
        
        # Periodic memory cleanup
        if batch_num % 4 == 0:
            MemoryManager.force_gc()
    
    logger.info(f"🎉 {collection_name}: Successfully inserted {inserted_count:,} / {total_docs:,} documents")
    return inserted_count

def create_manager_assignment_indexes(db):
    """Create specialized indexes for efficient manager assignment operations."""
    logger.info("🔍 Creating indexes for manager assignment operations...")
    
    # Critical indexes for manager assignment performance
    manager_indexes = [
        # Primary index for department-based queries
        ("employees", [("department_id", 1)], {"background": True}),
        
        # Compound index for efficient department + employee lookups
        ("employees", [("department_id", 1), ("employee_id", 1)], {"background": True}),
        
        # Index for manager updates
        ("employees", [("manager_employee_id", 1)], {"background": True}),
        
        # Compound index for update operations
        ("employees", [("employee_id", 1), ("manager_employee_id", 1)], {"background": True}),
        
        # Department primary key index
        ("departments", [("_id", 1)], {"background": True}),
        
        # Department manager lookup index
        ("departments", [("manager_employee_id", 1)], {"background": True}),
    ]
    
    for collection_name, index_spec, options in manager_indexes:
        try:
            collection = db[collection_name]
            index_name = collection.create_index(index_spec, **options)
            logger.info(f"✅ Created manager assignment index '{index_name}' on {collection_name}")
        except Exception as e:
            logger.warning(f"⚠️ Manager assignment index creation failed for {collection_name}: {e}")

def get_departments_in_batches(db, batch_size: int = 100):
    """Get department IDs in batches to avoid memory issues."""
    logger.info(f"📊 Fetching departments in batches of {batch_size}...")
    
    try:
        # Get all department IDs efficiently
        dept_cursor = db.departments.find({}, {"_id": 1}).batch_size(batch_size)
        dept_ids = [doc["_id"] for doc in dept_cursor]
        
        logger.info(f"✅ Found {len(dept_ids):,} departments")
        
        # Create batches
        dept_batches = []
        for i in range(0, len(dept_ids), batch_size):
            batch = dept_ids[i:i + batch_size]
            dept_batches.append(batch)
        
        logger.info(f"📦 Created {len(dept_batches)} department batches")
        return dept_batches
        
    except Exception as e:
        logger.error(f"❌ Error fetching departments: {e}")
        raise

def get_department_employee_stats(db, department_ids: List) -> List[Dict]:
    """Get employee statistics for a batch of departments efficiently with extended timeout."""
    # Split department_ids into chunks of 100
    CHUNK_SIZE = 100
    dept_id_chunks = [department_ids[i:i + CHUNK_SIZE] for i in range(0, len(department_ids), CHUNK_SIZE)]
    logger.info(f"🔄 Parallelizing department stats: {len(dept_id_chunks)} chunks of {CHUNK_SIZE} (total {len(department_ids)})")

    results = []
    def process_chunk(chunk):
        try:
            pipeline = [
                {"$match": {"department_id": {"$in": chunk}}},
                {"$project": {"employee_id": 1, "department_id": 1}},
                {"$group": {
                    "_id": "$department_id",
                    "employees": {"$push": "$employee_id"},
                    "count": {"$sum": 1}
                }},
                {"$limit": len(chunk) + 20}
            ]
            stats = list(db.employees.aggregate(
                pipeline,
                allowDiskUse=True,
                batchSize=50,
                maxTimeMS=900000,
                hint=[("department_id", 1)]
            ))
            return stats
        except Exception as e:
            logger.error(f"❌ Error in chunk: {e}")
            # Fallback: individual queries
            fallback_stats = []
            for dept_id in chunk:
                try:
                    count = db.employees.count_documents({"department_id": dept_id})
                    if count > 0:
                        employees = list(db.employees.find({"department_id": dept_id}, {"employee_id": 1}))
                        emp_ids = [emp["employee_id"] for emp in employees]
                        fallback_stats.append({"_id": dept_id, "employees": emp_ids, "count": count})
                except Exception as inner_e:
                    logger.warning(f"⚠️ Fallback failed for department {dept_id}: {inner_e}")
                    continue
            return fallback_stats

    # Use ProcessPoolExecutor to parallelize chunks
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(max_workers=min(8, len(dept_id_chunks))) as executor:
        future_to_chunk = {executor.submit(process_chunk, chunk): chunk for chunk in dept_id_chunks}
        for future in as_completed(future_to_chunk):
            try:
                chunk_result = future.result()
                results.extend(chunk_result)
            except Exception as e:
                logger.error(f"❌ Sub-worker failed: {e}")
                continue

    logger.info(f"✅ Parallel department stats complete: {len(results)} departments processed")
    return results
def assign_managers_for_department_batch(args: Tuple[List, int]) -> Tuple[int, int, PerformanceStats]:
    """Process manager assignments for a batch of departments with efficient queries."""
    dept_batch, worker_id = args
    process_id = os.getpid()
    start_time = datetime.now()
    
    logger.info(f"👨‍💼 Manager Worker {worker_id}: Processing batch of {len(dept_batch):,} departments...")
    
    # Create MongoDB connection for this worker
    client, db = create_optimized_connection()
    
    try:
        dept_updates = 0
        emp_updates = 0
        
        # Get employee statistics for this batch of departments
        dept_stats = get_department_employee_stats(db, dept_batch)
        logger.info(f"👨‍💼 Worker {worker_id}: Found stats for {len(dept_stats):,} departments")
        
        # Prepare bulk operations for this batch
        dept_update_ops = []
        emp_update_ops = []
        
        for dept_stat in dept_stats:
            dept_id = dept_stat["_id"]
            employee_ids = dept_stat["employees"]
            headcount = dept_stat["count"]
            
            if employee_ids and len(employee_ids) > 0:
                # Assign first employee as manager
                manager_id = employee_ids[0]
                
                # Department update operation
                dept_update_ops.append(
                    UpdateOne(
                        {"_id": dept_id},
                        {"$set": {
                            "headcount": headcount,
                            "manager_employee_id": manager_id,
                            "updated_at": datetime.now()
                        }}
                    )
                )
                
                # Employee manager assignment operations (skip the manager)
                for emp_id in employee_ids[1:]:
                    emp_update_ops.append(
                        UpdateOne(
                            {"employee_id": emp_id},
                            {"$set": {
                                "manager_employee_id": manager_id,
                                "updated_at": datetime.now()
                            }}
                        )
                    )
        
        # Execute bulk updates for departments
        if dept_update_ops:
            result = db.departments.bulk_write(dept_update_ops, ordered=False)
            dept_updates = result.modified_count
            logger.info(f"👨‍💼 Worker {worker_id}: Updated {dept_updates:,} departments")
        
        # Execute bulk updates for employees in optimized batches
        if emp_update_ops:
            batch_count = 0
            for i in range(0, len(emp_update_ops), BATCH_SIZE):
                batch_ops = emp_update_ops[i:i + BATCH_SIZE]
                result = db.employees.bulk_write(batch_ops, ordered=False)
                emp_updates += result.modified_count
                batch_count += 1
                
                # Log progress for large batches
                if batch_count % 5 == 0:
                    logger.info(f"👨‍💼 Worker {worker_id}: Processed {batch_count} employee batches, "
                               f"{emp_updates:,} updates so far")
                
                # Periodic memory cleanup
                if batch_count % 3 == 0:
                    MemoryManager.force_gc()
            
            logger.info(f"👨‍💼 Worker {worker_id}: Updated {emp_updates:,} employees with managers")
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        stats = PerformanceStats(
            process_id=process_id,
            records_processed=dept_updates + emp_updates,
            processing_time=processing_time,
            memory_usage_mb=MemoryManager.get_memory_usage()
        )
        
        logger.info(f"✅ Manager Worker {worker_id}: Completed in {processing_time:.2f}s "
                   f"({stats.records_processed/processing_time:.0f} updates/sec)")
        
        return dept_updates, emp_updates, stats
        
    finally:
        try:
            client.close()
        except:
            pass

def assign_managers_and_update_departments_parallel_staged(client, db):
    """Parallel manager assignment optimized for staged workflow with 100 dept_ids per worker."""
    logger.info("👨‍💼 Starting PARALLEL manager assignment for staged workflow...")
    start_time = datetime.now()
    
    # Get departments in batches of 100 department_ids per worker
    DEPT_BATCH_SIZE = 100  # Process exactly 100 departments per worker as requested
    dept_batches = get_departments_in_batches(db, DEPT_BATCH_SIZE)
    
    if not dept_batches:
        logger.warning("⚠️ No departments found for manager assignment")
        return
    
    logger.info(f"📊 Processing {len(dept_batches):,} department batches (100 dept_ids each)...")
    
    # Use optimal number of workers for department updates
    MANAGER_WORKERS = min(10, MAX_WORKERS // 4)  # Use quarter of cores, max 10
    
    # Distribute department batches across workers - each worker gets multiple batches
    worker_batches = []
    for i in range(MANAGER_WORKERS):
        start_idx = i * len(dept_batches) // MANAGER_WORKERS
        end_idx = (i + 1) * len(dept_batches) // MANAGER_WORKERS if i < MANAGER_WORKERS - 1 else len(dept_batches)
        
        if start_idx < len(dept_batches):
            # Each worker processes multiple batches of 100 dept_ids
            worker_dept_batches = dept_batches[start_idx:end_idx]
            if worker_dept_batches:
                # Flatten the batches for this worker
                worker_dept_batch = []
                for batch in worker_dept_batches:
                    worker_dept_batch.extend(batch)
                worker_batches.append((worker_dept_batch, i))
    
    logger.info(f"🔄 Created {len(worker_batches)} workers, processing ~100 dept_ids per batch")
    
    # Process batches in parallel
    all_stats = []
    total_dept_updates = 0
    total_emp_updates = 0
    
    logger.info(f"🚀 Starting {len(worker_batches)} parallel manager workers...")
    
    with ProcessPoolExecutor(max_workers=MANAGER_WORKERS) as executor:
        # Submit all jobs
        futures = {
            executor.submit(assign_managers_for_department_batch_staged, batch): i 
            for i, batch in enumerate(worker_batches)
        }
        
        # Collect results as they complete
        for future in as_completed(futures):
            try:
                dept_updates, emp_updates, stats = future.result()
                total_dept_updates += dept_updates
                total_emp_updates += emp_updates
                all_stats.append(stats)
                
                completed = len(all_stats)
                total_workers = len(worker_batches)
                logger.info(f"📈 Manager Progress: {completed}/{total_workers} workers completed "
                           f"({completed/total_workers*100:.1f}%) - "
                           f"Depts: {total_dept_updates:,}, Employees: {total_emp_updates:,}")
                
            except Exception as e:
                logger.error(f"❌ Manager worker process failed: {e}")
                raise
    
    # Calculate performance metrics
    total_time = (datetime.now() - start_time).total_seconds()
    total_records = total_dept_updates + total_emp_updates
    avg_throughput = total_records / total_time if total_time > 0 else 0
    
    logger.info("🎉 STAGED PARALLEL MANAGER ASSIGNMENT COMPLETED!")
    logger.info("=" * 60)
    logger.info(f"   ⏰ Total Time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
    logger.info(f"   🏢 Departments Updated: {total_dept_updates:,}")
    logger.info(f"   👥 Employees Updated: {total_emp_updates:,}")
    logger.info(f"   📊 Total Records: {total_records:,}")
    logger.info(f"   ⚡ Throughput: {avg_throughput:.0f} updates/second")
    logger.info("=" * 60)

def assign_managers_for_department_batch_staged(args: Tuple[List, int]) -> Tuple[int, int, PerformanceStats]:
    """Process manager assignments for a batch of departments in staged workflow (100 dept_ids per worker)."""
    dept_batch, worker_id = args
    process_id = os.getpid()
    start_time = datetime.now()
    
    logger.info(f"👨‍💼 Manager Worker {worker_id}: Processing batch of {len(dept_batch):,} departments...")
    
    # Create MongoDB connection for this worker
    client, db = create_optimized_connection()
    
    try:
        dept_updates = 0
        emp_updates = 0
        
        # Process departments in chunks of 100 as requested
        CHUNK_SIZE = 100
        dept_chunks = [dept_batch[i:i + CHUNK_SIZE] for i in range(0, len(dept_batch), CHUNK_SIZE)]
        
        for chunk_idx, dept_chunk in enumerate(dept_chunks):
            logger.info(f"👨‍💼 Worker {worker_id}: Processing chunk {chunk_idx + 1}/{len(dept_chunks)} "
                       f"({len(dept_chunk)} departments)")
            
            # Get employee statistics for this chunk of departments
            dept_stats = get_department_employee_stats(db, dept_chunk)
            logger.info(f"👨‍💼 Worker {worker_id}: Found stats for {len(dept_stats):,} departments in chunk")
            
            # Prepare bulk operations for this chunk
            dept_update_ops = []
            emp_update_ops = []
            
            for dept_stat in dept_stats:
                dept_id = dept_stat["_id"]
                employee_ids = dept_stat["employees"]
                headcount = dept_stat["count"]
                
                if employee_ids and len(employee_ids) > 0:
                    # Assign first employee as manager
                    manager_id = employee_ids[0]
                    
                    # Department update operation
                    dept_update_ops.append(
                        UpdateOne(
                            {"_id": dept_id},
                            {"$set": {
                                "headcount": headcount,
                                "manager_employee_id": manager_id,
                                "updated_at": datetime.now()
                            }}
                        )
                    )
                    
                    # Employee manager assignment operations (skip the manager)
                    for emp_id in employee_ids[1:]:
                        emp_update_ops.append(
                            UpdateOne(
                                {"employee_id": emp_id},
                                {"$set": {
                                    "manager_employee_id": manager_id,
                                    "updated_at": datetime.now()
                                }}
                            )
                        )
            
            # Execute bulk updates for departments
            if dept_update_ops:
                result = db.departments.bulk_write(dept_update_ops, ordered=False)
                dept_updates += result.modified_count
                logger.info(f"👨‍💼 Worker {worker_id}: Updated {result.modified_count:,} departments in chunk")
            
            # Execute bulk updates for employees in optimized batches
            if emp_update_ops:
                chunk_emp_updates = 0
                for i in range(0, len(emp_update_ops), BATCH_SIZE):
                    batch_ops = emp_update_ops[i:i + BATCH_SIZE]
                    result = db.employees.bulk_write(batch_ops, ordered=False)
                    chunk_emp_updates += result.modified_count
                
                emp_updates += chunk_emp_updates
                logger.info(f"👨‍💼 Worker {worker_id}: Updated {chunk_emp_updates:,} employees in chunk")
            
            # Memory cleanup after each chunk
            if chunk_idx % 2 == 0:
                MemoryManager.force_gc()
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        stats = PerformanceStats(
            process_id=process_id,
            records_processed=dept_updates + emp_updates,
            processing_time=processing_time,
            memory_usage_mb=MemoryManager.get_memory_usage()
        )
        
        logger.info(f"✅ Manager Worker {worker_id}: Completed in {processing_time:.2f}s "
                   f"({stats.records_processed/processing_time:.0f} updates/sec)")
        
        return dept_updates, emp_updates, stats
        
    finally:
        try:
            client.close()
        except:
            pass

def assign_managers_and_update_departments(client, db):
    """
    Wrapper function that chooses between parallel and sequential implementation.
    For 100M employees, always use parallel implementation for optimal performance.
    """
    # For large datasets, use parallel implementation
    if NUM_EMPLOYEES >= 1000000:  # 1M+ employees
        logger.info("🚀 Using PARALLEL manager assignment for large dataset...")
        assign_managers_and_update_departments_parallel(client, db)
    else:
        # Keep original sequential implementation for smaller datasets
        logger.info("🔄 Using sequential manager assignment for smaller dataset...")
        assign_managers_and_update_departments_sequential(client, db)

def assign_managers_and_update_departments_sequential(client, db):
    """Original sequential implementation - kept for smaller datasets."""
    logger.info("👨‍💼 Assigning managers and updating departments (Sequential)...")
    start_time = datetime.now()
    
    # Get department statistics using aggregation pipeline
    pipeline = [
        {"$group": {
            "_id": "$department_id",
            "employees": {"$push": "$employee_id"},
            "count": {"$sum": 1}
        }}
    ]
    
    dept_stats = list(db.employees.aggregate(pipeline, allowDiskUse=True))
    logger.info(f"📊 Processing {len(dept_stats):,} departments...")
    
    # Prepare bulk operations
    dept_update_ops = []
    emp_update_ops = []
    
    for dept_stat in dept_stats:
        dept_id = dept_stat["_id"]
        employee_ids = dept_stat["employees"]
        headcount = dept_stat["count"]
        
        if employee_ids:
            # Assign first employee as manager
            manager_id = employee_ids[0]
            
            # Department update operation
            dept_update_ops.append(
                UpdateOne(
                    {"_id": dept_id},
                    {"$set": {
                        "headcount": headcount,
                        "manager_employee_id": manager_id,
                        "updated_at": datetime.now()
                    }}
                )
            )
            
            # Employee manager assignment operations
            for emp_id in employee_ids[1:]:  # All except the manager
                emp_update_ops.append(
                    UpdateOne(
                        {"employee_id": emp_id},
                        {"$set": {
                            "manager_employee_id": manager_id,
                            "updated_at": datetime.now()
                        }}
                    )
                )
    
    # Execute bulk updates
    if dept_update_ops:
        result = db.departments.bulk_write(dept_update_ops, ordered=False)
        logger.info(f"✅ Updated {result.modified_count:,} departments")
    
    if emp_update_ops:
        # Update employees in batches
        total_emp_updates = 0
        for i in range(0, len(emp_update_ops), BATCH_SIZE):
            batch_ops = emp_update_ops[i:i + BATCH_SIZE]
            result = db.employees.bulk_write(batch_ops, ordered=False)
            total_emp_updates += result.modified_count
        
        logger.info(f"✅ Updated {total_emp_updates:,} employees with manager assignments")
    
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"🎯 Manager assignment completed in {duration:.2f}s")

def create_index_worker(args: Tuple[str, List, Dict, str]) -> Tuple[str, bool, str]:
    """Create a single index in a worker process."""
    collection_name, index_spec, options, uri = args
    process_id = os.getpid()
    
    try:
        # Create connection for this worker
        client, db = create_optimized_connection()
        
        collection = db[collection_name]
        index_name = collection.create_index(index_spec, background=True, **options)
        
        client.close()
        return collection_name, True, index_name
        
    except Exception as e:
        return collection_name, False, str(e)

def create_all_indexes_upfront(db):
    """Create ALL indexes BEFORE any data is inserted for optimal performance."""
    logger.info("🔍 Creating ALL database indexes BEFORE data loading...")
    start_time = datetime.now()
    
    # Comprehensive index definitions for all collections
    all_indexes = [
        # === DEPARTMENTS COLLECTION INDEXES ===
        ("departments", [("department_name", 1)], {"unique": True}, "Unique department names"),
        ("departments", [("department_code", 1)], {"unique": True}, "Unique department codes"),
        ("departments", [("is_active", 1)], {}, "Active department filtering"),
        ("departments", [("manager_employee_id", 1)], {}, "Department manager lookup"),
        ("departments", [("location", 1)], {}, "Department location queries"),
        
        # === EMPLOYEES COLLECTION INDEXES ===
        ("employees", [("employee_id", 1)], {"unique": True}, "Unique employee ID"),
        ("employees", [("employee_code", 1)], {"unique": True}, "Unique employee code"),
        ("employees", [("email", 1)], {"unique": True}, "Unique employee email"),
        ("employees", [("department_id", 1)], {}, "Department-based queries"),
        ("employees", [("manager_employee_id", 1)], {}, "Manager hierarchy queries"),
        ("employees", [("is_active", 1)], {}, "Active employee filtering"),
        ("employees", [("hire_date", 1)], {}, "Hire date queries"),
        ("employees", [("salary_inr", 1)], {}, "Salary range queries"),
        ("employees", [("employment_type", 1)], {}, "Employment type filtering"),
        ("employees", [("work_location", 1)], {}, "Work location queries"),
        ("employees", [("performance_rating", 1)], {}, "Performance analysis"),
        
        # === COMPOUND INDEXES FOR COMPLEX QUERIES ===
        ("employees", [("department_id", 1), ("employee_id", 1)], {}, "Dept + employee lookup"),
        ("employees", [("department_id", 1), ("is_active", 1)], {}, "Active employees by dept"),
        ("employees", [("department_id", 1), ("manager_employee_id", 1)], {}, "Dept hierarchy"),
        ("employees", [("manager_employee_id", 1), ("is_active", 1)], {}, "Active direct reports"),
        ("employees", [("is_active", 1), ("hire_date", 1)], {}, "Active employees by hire date"),
        ("employees", [("department_id", 1), ("salary_inr", 1)], {}, "Dept salary analysis"),
        ("employees", [("employment_type", 1), ("is_active", 1)], {}, "Employment type analysis"),
        
        # === PROFILES_LARGE COLLECTION INDEXES ===
        ("profiles_large", [("employee_id", 1)], {"unique": True}, "Unique profile per employee"),
        ("profiles_large", [("skills", 1)], {}, "Skill-based searches"),
        ("profiles_large", [("certifications.name", 1)], {}, "Certification searches"),
        ("profiles_large", [("education.degree", 1)], {}, "Education level queries"),
        ("profiles_large", [("project_history.role", 1)], {}, "Project role searches"),
        ("profiles_large", [("performance_reviews.rating", 1)], {}, "Performance analysis"),
        ("profiles_large", [("training_records.category", 1)], {}, "Training category searches"),
        ("profiles_large", [("awards_recognition.category", 1)], {}, "Awards category searches"),
    ]
    
    # Create indexes sequentially for reliability
    success_count = 0
    failed_indexes = []
    
    for collection_name, index_spec, options, description in all_indexes:
        try:
            collection = db[collection_name]
            
            # Check if index already exists
            existing_indexes = collection.list_indexes()
            index_key = dict(index_spec)
            index_exists = any(
                index.get('key', {}) == index_key 
                for index in existing_indexes
            )
            
            if not index_exists:
                index_name = collection.create_index(index_spec, **options)
                success_count += 1
                logger.info(f"✅ Created: {collection_name}.{index_name} - {description}")
            else:
                success_count += 1
                logger.info(f"✅ Exists: {collection_name} - {description}")
                
        except Exception as e:
            failed_indexes.append((collection_name, str(index_spec), str(e)))
            logger.warning(f"⚠️ Failed: {collection_name} {index_spec} - {e}")
    
    # Summary
    duration = (datetime.now() - start_time).total_seconds()
    logger.info("=" * 70)
    logger.info(f"📊 INDEX CREATION SUMMARY:")
    logger.info(f"   ✅ Successful: {success_count}/{len(all_indexes)} indexes")
    logger.info(f"   ❌ Failed: {len(failed_indexes)} indexes")
    logger.info(f"   ⏰ Duration: {duration:.2f} seconds")
    
    if failed_indexes:
        logger.warning("⚠️ FAILED INDEXES:")
        for collection, spec, error in failed_indexes:
            logger.warning(f"   - {collection}: {spec} -> {error}")
    
    logger.info("=" * 70)
    
    # Verify critical indexes exist
    critical_collections = ["employees", "departments", "profiles_large"]
    for collection_name in critical_collections:
        try:
            indexes = list(db[collection_name].list_indexes())
            logger.info(f"� {collection_name}: {len(indexes)} indexes ready")
        except Exception as e:
            logger.error(f"❌ Cannot verify {collection_name} indexes: {e}")
    
    return success_count, failed_indexes

def create_department_indexes_only(db):
    """Create indexes ONLY on department collection before data load."""
    logger.info("🔍 Creating indexes on department collection BEFORE data load...")
    start_time = datetime.now()
    
    department_indexes = [
        ([("department_name", 1)], {"unique": True}, "Unique department names"),
        ([("department_code", 1)], {"unique": True}, "Unique department codes"),
        ([("is_active", 1)], {}, "Active department filtering"),
        ([("manager_employee_id", 1)], {}, "Department manager lookup"),
        ([("location", 1)], {}, "Department location queries"),
    ]
    
    success_count = 0
    for index_spec, options, description in department_indexes:
        try:
            index_name = db.departments.create_index(index_spec, **options)
            success_count += 1
            logger.info(f"✅ Created department index: {index_name} - {description}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to create department index {index_spec}: {e}")
    
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"🎯 Department indexes created: {success_count}/{len(department_indexes)} in {duration:.2f}s")

def create_employee_indexes_parallel(db):
    """Create employee indexes AFTER employee data load, 3 indexes in parallel."""
    logger.info("🔍 Creating employee indexes AFTER employee load (3 in parallel)...")
    start_time = datetime.now()
    
    employee_indexes = [
        ([("employee_id", 1)], {"unique": True}, "Unique employee ID"),
        ([("employee_code", 1)], {"unique": True}, "Unique employee code"),  
        ([("email", 1)], {"unique": True}, "Unique employee email"),
        ([("department_id", 1)], {}, "Department-based queries"),
        ([("manager_employee_id", 1)], {}, "Manager hierarchy queries"),
        ([("is_active", 1)], {}, "Active employee filtering"),
        ([("hire_date", 1)], {}, "Hire date queries"),
        ([("salary_inr", 1)], {}, "Salary range queries"),
        ([("employment_type", 1)], {}, "Employment type filtering"),
        ([("work_location", 1)], {}, "Work location queries"),
        ([("performance_rating", 1)], {}, "Performance analysis"),
        ([("department_id", 1), ("employee_id", 1)], {}, "Dept + employee lookup"),
        ([("department_id", 1), ("is_active", 1)], {}, "Active employees by dept"),
        ([("department_id", 1), ("manager_employee_id", 1)], {}, "Dept hierarchy"),
        ([("manager_employee_id", 1), ("is_active", 1)], {}, "Active direct reports"),
        ([("is_active", 1), ("hire_date", 1)], {}, "Active employees by hire date"),
        ([("department_id", 1), ("salary_inr", 1)], {}, "Dept salary analysis"),
        ([("employment_type", 1), ("is_active", 1)], {}, "Employment type analysis"),
    ]
    
    from concurrent.futures import ThreadPoolExecutor
    
    def create_employee_index(args):
        index_spec, options, description = args
        try:
            index_name = db.employees.create_index(index_spec, **options)
            return True, index_name, description
        except Exception as e:
            return False, str(e), description
    
    # Process 3 indexes in parallel at a time
    success_count = 0
    for i in range(0, len(employee_indexes), 3):
        batch = employee_indexes[i:i+3]
        logger.info(f"🔄 Creating employee index batch {(i//3)+1}: {len(batch)} indexes in parallel...")
        
        with ThreadPoolExecutor(max_workers=3) as executor:
            results = list(executor.map(create_employee_index, batch))
        
        for (success, result, description), (index_spec, options, desc) in zip(results, batch):
            if success:
                success_count += 1
                logger.info(f"✅ Created employee index: {result} - {description}")
            else:
                logger.warning(f"⚠️ Failed employee index {index_spec}: {result}")
    
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"🎯 Employee indexes created: {success_count}/{len(employee_indexes)} in {duration:.2f}s")

def create_profile_indexes_final(db):
    """Create all indexes on profile_large collection AFTER profile data load."""
    logger.info("🔍 Creating indexes on profile_large collection AFTER profile load...")
    start_time = datetime.now()
    
    profile_indexes = [
        ([("employee_id", 1)], {"unique": True}, "Unique profile per employee"),
        ([("skills", 1)], {}, "Skill-based searches"),
        ([("certifications.name", 1)], {}, "Certification searches"),
        ([("education.degree", 1)], {}, "Education level queries"),
        ([("project_history.role", 1)], {}, "Project role searches"),
        ([("performance_reviews.rating", 1)], {}, "Performance analysis"),
        ([("training_records.category", 1)], {}, "Training category searches"),
        ([("awards_recognition.category", 1)], {}, "Awards category searches"),
    ]
    
    success_count = 0
    for index_spec, options, description in profile_indexes:
        try:
            index_name = db.profiles_large.create_index(index_spec, **options)
            success_count += 1
            logger.info(f"✅ Created profile index: {index_name} - {description}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to create profile index {index_spec}: {e}")
    
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"🎯 Profile indexes created: {success_count}/{len(profile_indexes)} in {duration:.2f}s")

def create_indexes(db):
    """
    Wrapper function that chooses between parallel and sequential index creation.
    For better performance, always use parallel index creation.
    """
    logger.info("🚀 Using PARALLEL index creation for optimal performance...")
    create_indexes_parallel(db)

def main():
    """Main function optimized for 100M employees with staged index creation workflow."""
    start_time = datetime.now()
    logger.info("🚀 Starting optimized employee data generation with STAGED workflow")
    logger.info(f"🐍 Python version: {sys.version}")
    logger.info(f"💻 Target: {NUM_EMPLOYEES:,} employees, {NUM_DEPARTMENTS:,} departments")
    logger.info(f"⚡ Workers: {MAX_WORKERS} employee workers, {PROFILE_WORKERS} profile workers")
    
    # Set multiprocessing start method for Python 3.12 performance
    if hasattr(mp, 'set_start_method'):
        try:
            mp.set_start_method('spawn', force=True)
        except RuntimeError:
            pass  # Already set
    
    # Create MongoDB connection before any DB operations
    client, db = create_optimized_connection()
    
    try:
        # Clean up existing collections
        logger.info("🧹 Dropping existing collections...")
        collections = ["departments", "employees", "profiles_large"]
        for collection_name in collections:
            db[collection_name].drop()
            logger.info(f"✅ Dropped {collection_name}")

        # === STAGE 1: Create all indexes on department collection BEFORE data load ===
        logger.info("🔍 STAGE 1: Creating all indexes on department collection BEFORE data load...")
        create_department_indexes_only(db)
        MemoryManager.force_gc()

        # === STAGE 2: Load department data ===
        logger.info("🏢 STAGE 2: Loading departments data...")
        departments_data = generate_departments()
        inserted_count = bulk_insert_optimized(db.departments, departments_data, "departments")
        departments_with_ids = list(db.departments.find({}, {"_id": 1, "department_name": 1}))
        logger.info(f"✅ Retrieved {len(departments_with_ids):,} departments with IDs")
        MemoryManager.force_gc()

        # === STAGE 3: Load employee data (no indexes yet) ===
        logger.info(f"👥 STAGE 3: Loading {NUM_EMPLOYEES:,} employees using {MAX_WORKERS} processes...")
        chunk_size = NUM_EMPLOYEES // MAX_WORKERS
        employee_chunks = []
        base_employee_id = 100001
        
        for i in range(MAX_WORKERS):
            start_idx = i * chunk_size
            end_idx = start_idx + chunk_size if i < MAX_WORKERS - 1 else NUM_EMPLOYEES
            employee_chunks.append((start_idx, end_idx, departments_with_ids, base_employee_id))
        
        all_employee_ids = []
        all_stats = []
        
        logger.info(f"🔄 Starting {len(employee_chunks)} employee workers for direct DB writes...")
        
        with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(generate_employee_chunk, chunk): i for i, chunk in enumerate(employee_chunks)}
            for future in as_completed(futures):
                try:
                    employee_ids, stats = future.result()
                    all_employee_ids.extend(employee_ids)
                    all_stats.append(stats)
                    logger.info(f"📈 Employee Progress: {len(all_employee_ids):,} / {NUM_EMPLOYEES:,} completed")
                except Exception as e:
                    logger.error(f"❌ Employee worker failed: {e}")
                    raise
        
        logger.info(f"✅ Generated {len(all_employee_ids):,} employees")
        MemoryManager.force_gc()

        # === STAGE 4: Create employee collection indexes AFTER employee load (3 in parallel) ===
        logger.info("🔍 STAGE 4: Creating employee indexes AFTER employee load (3 in parallel)...")
        create_employee_indexes_parallel(db)
        MemoryManager.force_gc()

        # === STAGE 5: Update departments with employee stats (100 department_ids per worker) ===
        logger.info("👨‍💼 STAGE 5: Updating departments with employee stats (100 dept_ids per worker)...")
        assign_managers_and_update_departments_parallel_staged(client, db)
        MemoryManager.force_gc()

        # === STAGE 6: Load profile_large data in parallel ===
        logger.info(f"📋 STAGE 6: Loading {NUM_EMPLOYEES:,} large profiles using {PROFILE_WORKERS} processes...")
        profile_chunk_size = len(all_employee_ids) // PROFILE_WORKERS
        profile_chunks = []
        
        for i in range(PROFILE_WORKERS):
            start_idx = i * profile_chunk_size
            end_idx = start_idx + profile_chunk_size if i < PROFILE_WORKERS - 1 else len(all_employee_ids)
            chunk_ids = all_employee_ids[start_idx:end_idx]
            profile_chunks.append((chunk_ids, i))
        
        total_profiles_inserted = 0
        profile_stats = []
        
        logger.info(f"🔄 Starting {len(profile_chunks)} profile workers for direct DB writes...")
        
        with ProcessPoolExecutor(max_workers=PROFILE_WORKERS) as executor:
            futures = {executor.submit(generate_large_profile_chunk, chunk): i for i, chunk in enumerate(profile_chunks)}
            for future in as_completed(futures):
                try:
                    profiles_inserted, stats = future.result()
                    total_profiles_inserted += profiles_inserted
                    profile_stats.append(stats)
                    logger.info(f"📈 Profile Progress: {total_profiles_inserted:,} / {NUM_EMPLOYEES:,} profiles inserted")
                except Exception as e:
                    logger.error(f"❌ Profile worker failed: {e}")
                    raise
        
        logger.info(f"✅ Generated {total_profiles_inserted:,} profiles")
        MemoryManager.force_gc()

        # === STAGE 7: Create all indexes on profile_large collection AFTER profile load ===
        logger.info("🔍 STAGE 7: Creating all indexes on profile_large collection AFTER profile load...")
        create_profile_indexes_final(db)
        MemoryManager.force_gc()

        # Final verification and performance summary
        total_time = (datetime.now() - start_time).total_seconds()
        
        # Verify data integrity
        logger.info("🔍 Verifying data integrity...")
        dept_count = db.departments.count_documents({})
        emp_count = db.employees.count_documents({})
        profile_count = db.profiles_large.count_documents({})
        
        # Calculate statistics
        total_records = dept_count + emp_count + profile_count
        avg_throughput = total_records / total_time
        
        # Performance Summary
        logger.info("🎉 STAGED DATA GENERATION COMPLETED SUCCESSFULLY!")
        logger.info("=" * 70)
        logger.info("📊 PERFORMANCE SUMMARY:")
        logger.info(f"   📈 Total Time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
        logger.info(f"   📊 Total Records: {total_records:,}")
        logger.info(f"   ⚡ Overall Throughput: {avg_throughput:.0f} records/second")
        logger.info(f"   🏢 Departments: {dept_count:,}")
        logger.info(f"   👥 Employees: {emp_count:,}")
        logger.info(f"   📋 Large Profiles: {profile_count:,}")
        logger.info("=" * 70)

        # Employee generation stats
        if all_stats:
            avg_emp_time = sum(s.processing_time for s in all_stats) / len(all_stats)
            avg_emp_memory = sum(s.memory_usage_mb for s in all_stats) / len(all_stats)
            logger.info(f"   👥 Avg Employee Gen Time: {avg_emp_time:.2f}s per process")
            logger.info(f"   💾 Avg Employee Memory: {avg_emp_memory:.1f}MB per process")

        # Profile generation stats
        if profile_stats:
            avg_profile_time = sum(s.processing_time for s in profile_stats) / len(profile_stats)
            avg_profile_memory = sum(s.memory_usage_mb for s in profile_stats) / len(profile_stats)
            logger.info(f"   📋 Avg Profile Gen Time: {avg_profile_time:.2f}s per process")
            logger.info(f"   💾 Avg Profile Memory: {avg_profile_memory:.1f}MB per process")

        logger.info("=" * 70)

        # Verification
        success = (dept_count == NUM_DEPARTMENTS and 
                  emp_count == NUM_EMPLOYEES and 
                  profile_count == NUM_EMPLOYEES)

        if success:
            logger.info("✅ DATA INTEGRITY VERIFIED!")
            logger.info("🚀 All collections have correct record counts with staged index creation")
        else:
            logger.warning("⚠️ DATA COUNT MISMATCH DETECTED!")
            logger.warning(f"Expected: {NUM_DEPARTMENTS:,} depts, {NUM_EMPLOYEES:,} employees, {NUM_EMPLOYEES:,} profiles")
            logger.warning(f"Actual: {dept_count:,} depts, {emp_count:,} employees, {profile_count:,} profiles")

        return success

    except Exception as e:
        logger.error(f"❌ Fatal error during staged data generation: {e}")
        raise
    finally:
        try:
            client.close()
            logger.info("🔌 MongoDB connection closed")
        except:
            pass

if __name__ == "__main__":
    try:
        success = main()
        logger.info("🏁 Script execution completed!")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("🛑 Script interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"💥 Script failed with error: {e}")
        sys.exit(1)
