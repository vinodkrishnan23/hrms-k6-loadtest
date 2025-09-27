import os
import sys
import multiprocessing as mp
from datetime import datetime
from pymongo import MongoClient, UpdateOne
import logging

# --- Configuration ---
MONGO_URI = "YOUR CONNECTION STRING HERE"
DB_NAME = "hrms"
EMPLOYEES_COLLECTION = "employees"
DEPARTMENTS_COLLECTION = "departments"

# --- Parallelization Tuning as per your request ---
WORKER_COUNT = 50
INITIAL_CHUNK_SIZE = 1000
PROCESSING_BATCH_SIZE = 5

# --- Setup Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(processName)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def update_department_chunk(department_ids_chunk):
    """
    Worker function to process a list of department IDs.
    It calculates headcount and finds a manager for each department in smaller batches.
    """
    # Each process must create its own client
    client = MongoClient(MONGO_URI, maxPoolSize=5)
    db = client[DB_NAME]
    employees_col = db[EMPLOYEES_COLLECTION]
    departments_col = db[DEPARTMENTS_COLLECTION]
    
    updates_processed = 0
    worker_pid = os.getpid() # Get the unique Process ID for this worker
    
    # Process the assigned chunk in smaller batches of 5
    for i in range(0, len(department_ids_chunk), PROCESSING_BATCH_SIZE):
        batch_dept_ids = department_ids_chunk[i:i + PROCESSING_BATCH_SIZE]
        
        if not batch_dept_ids:
            continue
            
        try:
            # Step 1: Efficiently get headcounts for the batch
            headcount_pipeline = [
                {"$match": {"department_id": {"$in": batch_dept_ids}}},
                {"$group": {"_id": "$department_id", "headcount": {"$sum": 1}}}
            ]
            headcount_results = employees_col.aggregate(headcount_pipeline)
            headcounts = {result["_id"]: result["headcount"] for result in headcount_results}

            # Step 2: Prepare bulk update operations
            bulk_operations = []
            for dept_id in batch_dept_ids:
                # Find a random employee from the department to be the manager
                manager_pipeline = [
                    {"$match": {"department_id": dept_id}},
                    {"$sample": {"size": 1}},
                    {"$project": {"_id": 0, "employee_id": 1}}
                ]
                manager_result = list(employees_col.aggregate(manager_pipeline))
                manager_id = manager_result[0]['employee_id'] if manager_result else None
                
                # Prepare the update operation
                update_doc = {
                    "$set": {
                        "headcount": headcounts.get(dept_id, 0),
                        "manager_employee_id": manager_id,
                        "updated_at": datetime.now()
                    }
                }
                bulk_operations.append(UpdateOne({"_id": dept_id}, update_doc))

            # Step 3: Execute the update for the batch of 5
            if bulk_operations:
                result = departments_col.bulk_write(bulk_operations, ordered=False)
                modified_count = result.modified_count
                updates_processed += modified_count
                
                # --- ADDED: Real-time update from the worker ---
                logger.info(f"Worker (PID {worker_pid}): Updated {modified_count} departments.")
                
        except Exception as e:
            logger.error(f"Worker (PID {worker_pid}): Error processing batch starting with dept ID {batch_dept_ids[0]}: {e}")

    client.close()
    return updates_processed


def main():
    """Main function to orchestrate the parallel department updates."""
    start_time = datetime.now()
    
    main_client = MongoClient(MONGO_URI)
    db = main_client[DB_NAME]
    
    logger.info(f"🚀 Starting Department Headcount Update using {WORKER_COUNT} workers.")
    
    logger.info("Fetching all department IDs...")
    try:
        all_dept_ids = [doc['_id'] for doc in db[DEPARTMENTS_COLLECTION].find({}, {"_id": 1})]
        if not all_dept_ids:
            logger.error("❌ No departments found in the collection. Aborting.")
            return
        logger.info(f"Found {len(all_dept_ids):,} departments to process.")
    except Exception as e:
        logger.error(f"Failed to fetch department IDs: {e}")
        return

    # Create the initial chunks of 1000 departments each
    initial_chunks = [
        all_dept_ids[i:i + INITIAL_CHUNK_SIZE] 
        for i in range(0, len(all_dept_ids), INITIAL_CHUNK_SIZE)
    ]
    logger.info(f"Divided work into {len(initial_chunks)} initial chunks of size {INITIAL_CHUNK_SIZE}.")

    main_client.close()

    # --- CHANGED: Removed tqdm and using a simpler loop to collect results ---
    total_departments_updated = 0
    with mp.Pool(processes=WORKER_COUNT) as pool:
        # Use imap_unordered to process chunks and get results as they are ready
        results = pool.imap_unordered(update_department_chunk, initial_chunks)
        # This loop will wait for all workers to finish
        for updated_count in results:
            total_departments_updated += updated_count
        
    end_time = datetime.now()
    
    logger.info("=" * 70)
    logger.info("🎉 DEPARTMENT UPDATE COMPLETED!")
    duration = (end_time - start_time).total_seconds()
    logger.info(f"   📈 Total Time: {duration:.2f}s ({(duration)/60:.1f} minutes)")
    logger.info(f"   📋 Departments Updated: {total_departments_updated:,} / {len(all_dept_ids):,}")
    if total_departments_updated > 0:
        throughput = total_departments_updated / duration
        logger.info(f"   ⚡ Overall Throughput: {throughput:,.1f} departments/second")
    logger.info("=" * 70)

if __name__ == "__main__":
    if hasattr(mp, 'set_start_method'):
        try:
            mp.set_start_method('spawn', force=True)
        except RuntimeError:
            pass
    main()