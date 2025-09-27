#!/usr/bin/env python3.12
"""
Optimized Historical Data Generator for 100M Employees
Optimized for 64-core machine with direct database writes
Generates attendance, payroll, and feedback data with maximum performance
"""

import os
import gc
import sys
import random
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta, date, time
from typing import List, Dict, Any, Tuple
from faker import Faker
from pymongo import MongoClient, InsertOne
import psutil
import logging
from dataclasses import dataclass

# Verify Python version
if sys.version_info < (3, 8):
    print("❌ Python 3.8+ required. Current version:", sys.version)
    sys.exit(1)

if sys.version_info >= (3, 12):
    print("🚀 Python 3.12+ detected - Enhanced performance mode enabled!")

# --- OPTIMIZED CONFIGURATION FOR 64-CORE MACHINE ---
MONGO_URI = "YOUR CONNECTION STRING HERE"
DB_NAME = "hrms"

# Performance optimized settings for 100M employees
MAX_WORKERS = 50           # Use most cores, leave some for system
BATCH_SIZE = 10000         # Documents per bulk_write operation
CHUNK_SIZE = 50000         # Employees per worker task/chunk
CONNECTION_POOL_SIZE = 80  # High connection pool for parallel operations

# Employee processing configuration
EMPLOYEE_BATCH_SIZE = 100  # Number of employees to process at a time within each worker

# Data generation parameters
YEARS_OF_HISTORY = 3       # Reduced from 10 years for faster generation
FEEDBACK_PER_YEAR = 2      # Mid-year and annual reviews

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
    employee_count: int
    attendance_records: int
    payroll_records: int
    feedback_records: int
    processing_time: float
    memory_usage_mb: float
    avg_throughput: float

class MemoryManager:
    """Enhanced memory management for large-scale processing."""
    @staticmethod
    def get_memory_usage() -> float:
        try:
            process = psutil.Process(os.getpid())
            return process.memory_info().rss / (1024 * 1024)
        except: return 0.0
    
    @staticmethod
    def force_gc():
        gc.collect()

def create_optimized_connection():
    """Create MongoDB connection optimized for high throughput."""
    try:
        available_compressors = ['zlib', 'zstd', 'snappy']
        compressors = ','.join(c for c in available_compressors if c in ['zlib', 'zstd', 'snappy'])
        
        client = MongoClient(
            MONGO_URI, maxPoolSize=CONNECTION_POOL_SIZE, minPoolSize=20,
            retryWrites=True, w='majority', readPreference='primary',
            compressors=compressors, connectTimeoutMS=30000,
            socketTimeoutMS=60000, maxIdleTimeMS=60000,
        )
        db = client[DB_NAME]
        client.admin.command('ping')
        return client, db
    except Exception as e:
        logger.error(f"❌ MongoDB connection failed: {e}")
        raise

def generate_optimized_attendance_data(employee_ids: List[int], fake: Faker) -> List[Dict]:
    """Generate attendance data with optimized algorithms."""
    attendance_docs = []
    today = date.today()
    start_date = today - timedelta(days=YEARS_OF_HISTORY * 365)
    status_choices = ["Present", "Leave", "Holiday", "Absent"]
    status_weights = [0.94, 0.03, 0.01, 0.02]
    
    for employee_id in employee_ids:
        current_date = start_date
        while current_date <= today:
            if current_date.weekday() < 5:
                status = random.choices(status_choices, weights=status_weights, k=1)[0]
                check_in, check_out = None, None
                if status == "Present":
                    check_in = datetime.combine(current_date, time(random.randint(8, 10), random.randint(0, 59)))
                    check_out = datetime.combine(current_date, time(random.randint(17, 19), random.randint(0, 59)))
                attendance_docs.append({
                    "employee_id": employee_id, "date": datetime.combine(current_date, time.min),
                    "status": status, "check_in": check_in, "check_out": check_out,
                    "created_at": datetime.now()
                })
            current_date += timedelta(days=1)
    return attendance_docs

def generate_optimized_payroll_data(employee_ids: List[int], fake: Faker) -> List[Dict]:
    """Generate payroll data with optimized algorithms."""
    payroll_docs = []
    today = date.today()
    start_year = today.year - YEARS_OF_HISTORY
    salary_base_ranges = [(400000, 800000), (800000, 1500000), (1500000, 3000000), (3000000, 8000000)]
    
    for employee_id in employee_ids:
        salary_range = random.choice(salary_base_ranges)
        base_salary = random.randint(*salary_range)
        for year in range(start_year, today.year + 1):
            for month in range(1, 13):
                if date(year, month, 1) > today: break
                monthly_deductions = round(base_salary * random.uniform(0.15, 0.25), 2)
                monthly_bonus = 0 if random.random() > 0.1 else random.randint(10000, base_salary // 4)
                payroll_docs.append({
                    "employee_id": employee_id, "pay_period_start": datetime(year, month, 1),
                    "pay_period_end": datetime(year, month, 28), "base_salary_inr": base_salary,
                    "bonus_inr": monthly_bonus, "deductions_inr": monthly_deductions,
                    "net_pay_inr": base_salary + monthly_bonus - monthly_deductions,
                    "pay_date": datetime(year, month, 28), "created_at": datetime.now()
                })
    return payroll_docs

def generate_optimized_feedback_data(employee_ids: List[int], fake: Faker) -> List[Dict]:
    """Generate feedback data with optimized algorithms."""
    feedback_docs = []
    today = date.today()
    start_year = today.year - YEARS_OF_HISTORY
    review_types = [("Mid-Year", 6, 15, 28), ("Annual", 12, 10, 20)]
    comment_templates = [fake.paragraph(nb_sentences=3) for _ in range(100)]
    
    for employee_id in employee_ids:
        reviewer_id = random.randint(100001, 100200)
        for year in range(start_year, today.year + 1):
            for review_type, month, start_day, end_day in review_types:
                review_date = datetime(year, month, random.randint(start_day, end_day))
                if review_date.date() > today: continue
                feedback_docs.append({
                    "employee_id": employee_id, "reviewer_id": reviewer_id,
                    "review_date": review_date, "review_type": review_type,
                    "rating": round(random.uniform(2.5, 5.0), 1),
                    "comments": random.choice(comment_templates), "created_at": datetime.now()
                })
    return feedback_docs

def bulk_write_optimized(collection, documents: List[Dict], collection_name: str, worker_id: int) -> int:
    """Bulk write optimized for high throughput with batching."""
    if not documents: return 0
    try:
        start_time = datetime.now()
        operations = [InsertOne(doc) for doc in documents]
        result = collection.bulk_write(operations, ordered=False)
        duration = (datetime.now() - start_time).total_seconds()
        inserted_count = result.inserted_count
        logger.info(f"Worker {worker_id} - {collection_name}: {inserted_count:,} docs in {duration:.2f}s ({inserted_count/duration:.0f} docs/sec)")
        return inserted_count
    except Exception as e:
        logger.error(f"❌ Worker {worker_id} - {collection_name} failed: {e}")
        return 0

def generate_and_load_data_for_chunk(args: Dict[str, Any]) -> PerformanceStats:
    """
    Worker function that processes a range of employee_ids,
    fetching actual employee IDs from DB and loading data for every 100 employees at a time.
    """
    start_employee_id, end_employee_id, worker_id = args["start_id"], args["end_id"], args["worker_id"]
    process_id = os.getpid()
    start_time = datetime.now()
    
    logger.info(f"🔄 Worker {worker_id}: Processing employee_id range [{start_employee_id:,} - {end_employee_id:,}]")
    logger.info(f"📊 Using batch size of {EMPLOYEE_BATCH_SIZE} employees per batch")
    
    client, db = create_optimized_connection()
    
    try:
        fake = Faker('en_US')
        Faker.seed(random.randint(1, 100000) + process_id)
        
        total_attendance, total_payroll, total_feedback = 0, 0, 0
        batch_count = 0
        processed_employees = 0
        
        # Fetch employee IDs in this range in batches of EMPLOYEE_BATCH_SIZE
        source_col = db.employees
        last_processed_id = start_employee_id - 1
        
        while last_processed_id < end_employee_id:
            # Fetch next batch of employee IDs from the assigned range
            id_query = {
                "employee_id": {
                    "$gt": last_processed_id,
                    "$lte": end_employee_id
                }
            }
            
            employee_ids_cursor = source_col.find(
                id_query, 
                {"employee_id": 1, "_id": 0}
            ).sort("employee_id", 1).limit(EMPLOYEE_BATCH_SIZE)
            
            batch_employee_ids = [doc['employee_id'] for doc in employee_ids_cursor]
            
            if not batch_employee_ids:
                break  # No more employee IDs in this range
            
            batch_count += 1
            processed_employees += len(batch_employee_ids)
            
            logger.info(f"🔄 Worker {worker_id} - Batch {batch_count}: Processing {len(batch_employee_ids)} employee IDs "
                       f"(IDs: {batch_employee_ids[0]}-{batch_employee_ids[-1]})")

            # Generate and write attendance data for this batch
            attendance_docs = generate_optimized_attendance_data(batch_employee_ids, fake)
            total_attendance += bulk_write_optimized(db.attendance, attendance_docs, "attendance", worker_id)
            del attendance_docs
            
            # Generate and write payroll data for this batch
            payroll_docs = generate_optimized_payroll_data(batch_employee_ids, fake)
            total_payroll += bulk_write_optimized(db.payroll, payroll_docs, "payroll", worker_id)
            del payroll_docs

            # Generate and write feedback data for this batch
            feedback_docs = generate_optimized_feedback_data(batch_employee_ids, fake)
            total_feedback += bulk_write_optimized(db.feedback, feedback_docs, "feedback", worker_id)
            del feedback_docs

            # Force garbage collection after each batch
            MemoryManager.force_gc()
            
            # Update last processed ID for next iteration
            last_processed_id = batch_employee_ids[-1]
            
            # Log progress for this worker
            if batch_count % 10 == 0:
                total_records_so_far = total_attendance + total_payroll + total_feedback
                logger.info(f"📊 Worker {worker_id}: Completed {batch_count} batches, "
                           f"processed {processed_employees:,} employees, "
                           f"inserted {total_records_so_far:,} records so far "
                           f"(batch size: {EMPLOYEE_BATCH_SIZE})")
        
        processing_time = (datetime.now() - start_time).total_seconds()
        total_records = total_attendance + total_payroll + total_feedback
        avg_throughput = total_records / processing_time if processing_time > 0 else 0
        
        stats = PerformanceStats(
            process_id=process_id, employee_count=processed_employees,
            attendance_records=total_attendance, payroll_records=total_payroll,
            feedback_records=total_feedback, processing_time=processing_time,
            memory_usage_mb=MemoryManager.get_memory_usage(), avg_throughput=avg_throughput
        )
        
        logger.info(f"✅ Worker {worker_id}: Completed all {batch_count} batches, "
                   f"processed {processed_employees:,} employees, "
                   f"inserted {total_records:,} records in {processing_time:.2f}s")
        return stats
        
    finally:
        client.close()

def create_indexes(db):
    """Create optimized indexes for better query performance."""
    logger.info("🔍 Creating database indexes...")
    index_ops = [
        ("attendance", [("employee_id", 1), ("date", 1)]), ("payroll", [("employee_id", 1), ("pay_period_start", 1)]),
        ("feedback", [("employee_id", 1), ("review_date", 1)]), ("feedback", [("reviewer_id", 1)]),
    ]
    for col, spec in index_ops:
        try: db[col].create_index(spec)
        except Exception as e: logger.warning(f"⚠️ Index creation failed for {col}: {e}")

def main():
    """Main function that uses min/max employee IDs to create range-based chunks."""
    start_time = datetime.now()
    logger.info("🚀 Starting optimized historical data generation")
    
    main_client, main_db = create_optimized_connection()
    
    try:
        # Use min/max queries instead of fetching all employee IDs
        logger.info("📊 Finding min and max employee_id from database...")
        source_col = main_db.employees
        
        # Get min employee_id
        min_doc = source_col.find({}, {"employee_id": 1, "_id": 0}).sort("employee_id", 1).limit(1)
        min_employee_id = next(min_doc, {}).get('employee_id')
        
        # Get max employee_id  
        max_doc = source_col.find({}, {"employee_id": 1, "_id": 0}).sort("employee_id", -1).limit(1)
        max_employee_id = next(max_doc, {}).get('employee_id')
        
        if min_employee_id is None or max_employee_id is None:
            logger.error("❌ No employees found. Please run employee generation first.")
            return False
            
        total_id_range = max_employee_id - min_employee_id + 1
        logger.info(f"✅ Employee ID range: {min_employee_id:,} to {max_employee_id:,} (range: {total_id_range:,})")
        
        logger.info("🧹 Dropping existing historical data collections...")
        for col_name in ["attendance", "payroll", "feedback"]: 
            main_db[col_name].drop()
        
        create_indexes(main_db)
        
        # Create range-based chunks for workers
        logger.info(f"📋 Creating range-based chunks for {MAX_WORKERS} workers...")
        
        # Calculate chunk size for distributing employee ID ranges among workers
        range_per_worker = total_id_range // MAX_WORKERS
        remainder = total_id_range % MAX_WORKERS
        
        work_chunks = []
        current_start = min_employee_id
        
        for worker_id in range(MAX_WORKERS):
            # Add one extra to first 'remainder' workers to distribute remainder evenly
            chunk_range = range_per_worker + (1 if worker_id < remainder else 0)
            chunk_end = current_start + chunk_range - 1
            
            # Ensure we don't exceed max_employee_id
            if chunk_end > max_employee_id:
                chunk_end = max_employee_id
            
            if current_start <= max_employee_id:
                work_chunks.append({
                    "start_id": current_start,
                    "end_id": chunk_end,
                    "worker_id": worker_id
                })
                logger.info(f"📦 Worker {worker_id}: Assigned range [{current_start:,} - {chunk_end:,}] "
                           f"({chunk_end - current_start + 1:,} IDs, will process in batches of {EMPLOYEE_BATCH_SIZE})")
                current_start = chunk_end + 1
        
        logger.info(f"📊 Created {len(work_chunks)} range-based worker chunks")
        logger.info(f"💡 Each worker will fetch employee IDs from DB in batches of {EMPLOYEE_BATCH_SIZE} and process them")

        all_stats = []
        logger.info(f"🔄 Starting {len(work_chunks)} parallel workers...")
        
        with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(generate_and_load_data_for_chunk, chunk): i for i, chunk in enumerate(work_chunks)}
            for future in as_completed(futures):
                try:
                    stats = future.result()
                    all_stats.append(stats)
                    logger.info(f"📈 Progress: {len(all_stats)}/{len(work_chunks)} workers completed "
                               f"({len(all_stats)/len(work_chunks)*100:.1f}%)")
                except Exception as e:
                    logger.error(f"❌ Worker process failed: {e}")

        total_time = (datetime.now() - start_time).total_seconds()
        
        total_records = sum(s.attendance_records + s.payroll_records + s.feedback_records for s in all_stats)
        total_employees_processed = sum(s.employee_count for s in all_stats)
        avg_throughput = total_records / total_time if total_time > 0 else 0
        
        logger.info("🎉 HISTORICAL DATA GENERATION COMPLETED!")
        logger.info("=" * 80)
        logger.info(f"   ⏰ Total Time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
        logger.info(f"   👥 Employees Processed: {total_employees_processed:,}")
        logger.info(f"   📊 Total Records Generated: {total_records:,}")
        logger.info(f"   ⚡ Overall Throughput: {avg_throughput:.0f} records/second")
        if total_employees_processed > 0:
            logger.info(f"   🔢 Avg Records per Employee: {total_records/total_employees_processed:.1f}")
        logger.info("=" * 80)
        
        return True
        
    finally:
        main_client.close()

if __name__ == "__main__":
    if hasattr(mp, 'set_start_method'):
        try: mp.set_start_method('spawn', force=True)
        except RuntimeError: pass
    
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("🛑 Script interrupted by user")
        sys.exit(1)
