import os
import sys
import random
import time
import multiprocessing as mp
from datetime import datetime, timedelta
from faker import Faker
from pymongo import MongoClient
import logging
from tqdm import tqdm

# --- Configuration ---
MONGO_URI = "YOUR CONNECTION STRING HERE"
DB_NAME = "hrms"
SOURCE_COLLECTION = "employees"
DEST_COLLECTION = "profiles_large"

# --- Performance Tuning ---
WORKER_COUNT = 50
CHUNK_SIZE = 50000 
ID_FETCH_BATCH_SIZE = 5000
PROFILE_INSERT_BATCH_SIZE = 1000 # The commit interval for logging

# --- Setup Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(processName)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def generate_and_load_chunk(work_chunk):
    """
    Main worker function. Receives a range of employee_ids to work on,
    fetches them in batches, generates profiles, and inserts them with commit logging.
    """
    worker_id = work_chunk["worker_id"]
    min_id = work_chunk["min_id"]
    max_id = work_chunk["max_id"]
    
    client = MongoClient(MONGO_URI, maxPoolSize=5)
    db = client[DB_NAME]
    source_col = db[SOURCE_COLLECTION]
    dest_col = db[DEST_COLLECTION]
    
    fake = Faker('en_US')
    Faker.seed(random.randint(1, 100000) + worker_id)
    
    total_inserted_in_worker = 0
    last_processed_employee_id = min_id - 1
    
    project_roles = ["Lead", "Developer", "Tester", "Analyst", "Coordinator", "Manager", "Architect"]
    technologies = ["Python", "Java", "JavaScript", "React", "Node.js", "MongoDB", "PostgreSQL", 
                   "AWS", "Docker", "Kubernetes", "Jenkins", "Git", "Agile", "Scrum"]
    course_providers = ["Coursera", "Udemy", "LinkedIn Learning", "Pluralsight", "edX"]

    try:
        while True:
            id_query = {"employee_id": {"$gt": last_processed_employee_id, "$lte": max_id}}
            id_cursor = source_col.find(id_query, {"employee_id": 1, "_id": 0}).sort("employee_id", 1).limit(ID_FETCH_BATCH_SIZE)
            
            employee_ids_batch = [doc['employee_id'] for doc in id_cursor]
            
            if not employee_ids_batch:
                break 

            profiles_to_insert = []
            for employee_id in employee_ids_batch:
                # --- Profile Schema Generation ---
                project_history = []
                for _ in range(75):
                    start_dt = datetime.combine(fake.past_date(start_date="-4y"), datetime.min.time())
                    end_dt = start_dt + timedelta(days=random.randint(30, 365))
                    project_history.append({
                        "project_name": fake.bs().title(), "project_code": f"PRJ-{random.randint(1000, 9999)}",
                        "role": random.choice(project_roles), "start_date": start_dt, "end_date": end_dt,
                        "manager_feedback": fake.paragraph(nb_sentences=1),
                        "team_members": [fake.name() for _ in range(random.randint(2, 5))],
                        "technologies_used": random.choices(technologies, k=random.randint(2, 5)),
                        "project_status": random.choice(["Completed", "In Progress", "On Hold"]),
                        "budget": random.randint(100_000, 10_000_000), "client": fake.company(),
                        "achievements": [fake.sentence() for _ in range(random.randint(1, 2))]
                    })

                profile = {
                    "employee_id": employee_id, "bio": fake.paragraph(nb_sentences=10),
                    "skills": random.choices(technologies + [fake.word() for _ in range(20)], k=random.randint(15, 25)),
                    "certifications": [{
                        "name": fake.bs().title(), "issuing_authority": fake.company(),
                        "issue_date": datetime.combine(fake.past_date(start_date="-5y"), datetime.min.time()),
                        "expiry_date": datetime.combine(fake.future_date(end_date="+3y"), datetime.min.time()),
                        "credential_id": fake.uuid4(), "verification_url": fake.url()
                    } for _ in range(random.randint(3, 8))],
                    "education": [
                        { "degree": random.choice(["B.Tech", "B.Sc", "BCA"]), "university": fake.company() + " University",
                          "year": random.randint(2010, 2018), "specialization": fake.bs(), "cgpa": round(random.uniform(6.5, 9.5), 2) },
                        { "degree": random.choice(["M.Tech", "MBA", "M.Sc"]), "university": fake.company() + " Institute",
                          "year": random.randint(2018, 2022), "specialization": fake.bs(), "cgpa": round(random.uniform(7.0, 9.8), 2) }],
                    "project_history": project_history,
                    "training_records": [{
                        "course_name": fake.bs().title(), "provider": random.choice(course_providers),
                        "completion_date": datetime.combine(fake.past_date(start_date="-2y"), datetime.min.time()),
                        "certificate_id": fake.uuid4(), "score": random.randint(75, 100), "duration_hours": random.randint(10, 80),
                        "category": random.choice(["Technical", "Leadership", "Communication", "Domain"])
                    } for _ in range(random.randint(5, 12))],
                    "performance_reviews": [{
                        "review_period": f"Q{i+1} 2024", "rating": random.randint(3, 5), "reviewer": fake.name(),
                        "comments": fake.paragraph(nb_sentences=3), "goals_met": random.randint(70, 100),
                        "areas_of_improvement": [fake.sentence() for _ in range(2)], "strengths": [fake.sentence() for _ in range(3)]
                    } for i in range(4)],
                    "leave_history": [{
                        "leave_type": random.choice(["Annual", "Sick", "Personal"]),
                        "start_date": datetime.combine(fake.past_date(start_date="-2y"), datetime.min.time()),
                        "end_date": datetime.combine(fake.past_date(start_date="-2y"), datetime.min.time()) + timedelta(days=random.randint(1, 10)),
                        "status": "Approved", "reason": fake.sentence(), "approver": fake.name()
                    } for _ in range(random.randint(3, 12))],
                    "awards_recognition": [{ "award_name": fake.bs().title(),
                        "date_received": datetime.combine(fake.past_date(start_date="-3y"), datetime.min.time()),
                        "description": fake.paragraph(nb_sentences=2),
                        "category": random.choice(["Performance", "Innovation", "Leadership"])
                    } for _ in range(random.randint(0, 4))],
                    "created_at": datetime.now(), "updated_at": datetime.now()
                }
                profiles_to_insert.append(profile)

                # Write to DB in smaller sub-batches
                if len(profiles_to_insert) >= PROFILE_INSERT_BATCH_SIZE:
                    dest_col.insert_many(profiles_to_insert, ordered=False)
                    
                    # --- ADDED: Debugging log for each commit ---
                    num_inserted = len(profiles_to_insert)
                    total_inserted_in_worker += num_inserted
                    logger.info(f"Worker (Chunk #{worker_id}): Committed {num_inserted} profiles. Total for this worker: {total_inserted_in_worker:,}")
                    # --- END OF CHANGE ---
                    
                    profiles_to_insert.clear()

            # After the loop, insert any remaining profiles
            if profiles_to_insert:
                dest_col.insert_many(profiles_to_insert, ordered=False)
                total_inserted_in_worker += len(profiles_to_insert)

            last_processed_employee_id = employee_ids_batch[-1]

    except Exception as e:
        logger.error(f"Worker (Chunk #{worker_id}): CRITICAL ERROR: {e}")
    finally:
        client.close()
        
    return total_inserted_in_worker


def main():
    """Main function to orchestrate the parallel profile generation."""
    start_time = time.time()
    
    main_client = MongoClient(MONGO_URI)
    db = main_client[DB_NAME]
    source_col = db[SOURCE_COLLECTION]
    
    logger.info(f"🚀 Starting Profile Generation for employees in '{SOURCE_COLLECTION}' using {WORKER_COUNT} workers.")
    
    logger.info("Dropping destination collection for a fresh start...")
    db[DEST_COLLECTION].drop()
    
    logger.info("Calculating employee ID range using separate min and max queries...")
    min_doc = source_col.find({}, {"employee_id": 1, "_id": 0}).sort("employee_id", 1).limit(1)
    min_employee_id = next(min_doc, {}).get('employee_id')

    max_doc = source_col.find({}, {"employee_id": 1, "_id": 0}).sort("employee_id", -1).limit(1)
    max_employee_id = next(max_doc, {}).get('employee_id')
    
    if min_employee_id is None or max_employee_id is None:
        logger.error(f"❌ Could not determine min/max employee_id. Aborting.")
        return
    
    logger.info(f"Employee ID Range to process: {min_employee_id:,} to {max_employee_id:,}")
    
    work_chunks = []
    chunk_id_counter = 0
    current_id = min_employee_id
    while current_id <= max_employee_id:
        start_id = current_id
        end_id = current_id + CHUNK_SIZE - 1
        if end_id > max_employee_id:
            end_id = max_employee_id
        
        work_chunks.append({"worker_id": chunk_id_counter, "min_id": start_id, "max_id": end_id})
        current_id += CHUNK_SIZE
        chunk_id_counter += 1

    main_client.close()
    
    logger.info(f"Divided the total work into {len(work_chunks)} chunks of up to {CHUNK_SIZE:,} IDs each.")

    total_profiles_inserted = 0
    
    with mp.Pool(processes=WORKER_COUNT) as pool:
        results = list(tqdm(pool.imap_unordered(generate_and_load_chunk, work_chunks), total=len(work_chunks), desc="Processing Chunks"))
        total_profiles_inserted = sum(results)
        
    end_time = time.time()
    
    logger.info("=" * 70)
    logger.info("🎉 PROFILE GENERATION COMPLETED!")
    logger.info(f"   📈 Total Time: {end_time - start_time:.2f}s ({(end_time - start_time)/60:.1f} minutes)")
    logger.info(f"   📋 Profiles Generated & Inserted: {total_profiles_inserted:,}")
    if total_profiles_inserted > 0:
        throughput = total_profiles_inserted / (end_time - start_time)
        logger.info(f"   ⚡ Overall Throughput: {throughput:,.0f} profiles/second")
    logger.info("=" * 70)

if __name__ == "__main__":
    main()
