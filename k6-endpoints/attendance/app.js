const express = require("express");
const { MongoClient } = require("mongodb");
const { faker } = require("@faker-js/faker");

const app = express();
app.use(express.json());

const uri = process.env.MONGO_URI || "mongodb://localhost:27017";

// ==============================================================================
//  PERFORMANCE FIX: CONFIGURED MONGO CLIENT FOR HIGH CONCURRENCY
// ==============================================================================
// This configuration is critical for handling high load from k6.
// It creates a large pool of connections so that concurrent requests don't have
// to wait for a free connection, which was the cause of high latency spikes.
const client = new MongoClient(uri, {
  minPoolSize: 100,       // Maintain at least 100 connections ready to go.
  maxPoolSize: 1000,      // Allow up to 1000 simultaneous connections, matching max VUs.
  waitQueueTimeoutMS: 5000,  // If the pool is full, a request will wait 5s before timing out.
  readPreference: "secondaryPreferred"
});

let attendance;

// ==============================================================================
//                                API ENDPOINTS
// ==============================================================================

// ---- TEST LOGIC FIX: Endpoint to provide valid IDs for the k6 script ----
// This endpoint allows the k6 setup function to fetch a list of employee IDs
// that are guaranteed to exist, eliminating 404 errors in the read test.
app.get("/get-all-ids", async (req, res) => {
  try {
    const cursor = attendance.find({}, { projection: { employee_id: 1, _id: 0 } });
    const docs = await cursor.toArray();
    const ids = docs.map(d => d.employee_id);
    res.json(ids);
  } catch (err) {
    console.error("Error fetching all IDs:", err);
    res.status(500).json({ error: err.message });
  }
});


// ---- Point Read ----
app.get("/find", async (req, res) => {
  try {
    console.log("Attendance - /find query - initiated")
    const doc = await attendance.find({status: { $ne: "Leave" },
  date: {
    $gte: new Date("2023-09-15T00:00:00.000Z"),
    $lte: new Date("2023-09-30T23:59:59.000Z")
  }},{ projection: { employee_id: 1 } }).limit(100).toArray();
    console.log("Attendance - /find query - finished")
    if (!doc) return res.status(404).json({ error: "Not found" });
    res.json(doc);
  } catch (err) {
    console.error("Error in /find endpoint:", err); 
    res.status(500).json({ error: err.message });
  }
});

/**
 * POST /aggregate
 * Executes a MongoDB aggregation pipeline provided in the request body.
 *
 * Request Body Format:
 * {
 * "pipeline": [ ... aggregation stages ... ]
 * }
 */
app.post('/aggregate', async (req, res) => {
    // 1. Extract the pipeline from the request body
    const { pipeline } = req.body;

    // 2. Validate that the pipeline exists and is an array
    if (!pipeline || !Array.isArray(pipeline)) {
        return res.status(400).json({ 
            error: "Request body must contain a 'pipeline' key with an array of aggregation stages." 
        });
    }

    try {
        // 3. Execute the aggregation pipeline on the 'attendance' collection
        //    The .aggregate() method takes the array of stages directly.
	console.log("Attendance - /agg query - initiated")
        const results = await attendance.aggregate(pipeline).toArray();
        onsole.log("Attendance - /agg query - finished")
        // 4. Send the results back to the client
        res.json(results);

    } catch (err) {
        // 5. Handle any errors during the database operation
        console.error("Aggregation pipeline error:", err);
        res.status(500).json({ error: "An error occurred during the aggregation.", details: err.message });
    }
});


// ==============================================================================
//                                SERVER STARTUP
// ==============================================================================
async function start() {
  try {
    await client.connect();
    console.log("✅ Connected to MongoDB");
    const db = client.db("hrms")
    attendance = db.collection("attendance");
    app.listen(3002, () =>
      console.log("🚀 Mongo API running on http://localhost:3002")
    );
  } catch (err) {
    console.error("❌ Mongo connection error:", err);
    process.exit(1);
  }
}

start();

