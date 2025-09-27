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

let profiles_large;
//2552000
// ---- Helper function to generate a mock employee document ----
function generateProfileLarge(id) {
  // Helper arrays for more realistic random data
  const technologies = ["Java", "Python", "JavaScript", "React", "Node.js", "MongoDB", "PostgreSQL", "Docker", "Kubernetes", "AWS", "Git", "Jenkins", "Agile", "Scrum"];
  const projectRoles = ["Developer", "Lead", "Architect", "Manager", "Tester", "Analyst", "Coordinator"];
  const leaveTypes = ["Sick", "Annual", "Personal", "Maternity"];

  return {
    employee_id: id,
    bio: faker.lorem.paragraph(5),
    skills: [...new Set(faker.helpers.arrayElements(technologies, faker.number.int({ min: 5, max: 15 }))), ...faker.lorem.words(5).split(' ')],

    // --- Certifications (Array of Objects) ---
    certifications: Array.from({ length: faker.number.int({ min: 2, max: 8 }) }, () => {
        const issueDate = faker.date.past({ years: 5 });
        return {
            name: faker.company.catchPhrase(),
            issuing_authority: faker.company.name(),
            issue_date: issueDate,
            expiry_date: faker.date.future({ years: 3, refDate: issueDate }),
            credential_id: faker.string.uuid(),
            verification_url: faker.internet.url(),
        };
    }),

    // --- Education History (Array of Objects) ---
    education: Array.from({ length: faker.number.int({ min: 1, max: 3 }) }, () => ({
        degree: faker.helpers.arrayElement(["B.Tech", "M.Tech", "BCA", "MCA", "MBA"]),
        university: `${faker.location.city()} University`,
        year: faker.number.int({ min: 2005, max: 2022 }),
        specialization: faker.hacker.adjective() + ' ' + faker.hacker.noun(),
        cgpa: faker.number.float({ min: 6.5, max: 9.5, precision: 0.01 }),
    })),
    
    // --- Project History (Array of Objects) ---
    project_history: Array.from({ length: faker.number.int({ min: 3, max: 10 }) }, () => {
        const startDate = faker.date.past({ years: 4 });
        return {
            project_name: faker.company.catchPhrase(),
            project_code: `PRJ-${faker.number.int({ min: 1000, max: 9999 })}`,
            role: faker.helpers.arrayElement(projectRoles),
            start_date: startDate,
            end_date: faker.date.between({ from: startDate, to: new Date() }),
            manager_feedback: faker.lorem.sentence(),
            team_members: Array.from({ length: faker.number.int({ min: 2, max: 5 }) }, () => faker.person.fullName()),
            technologies_used: [...new Set(faker.helpers.arrayElements(technologies, faker.number.int({ min: 2, max: 5 })))],
            project_status: faker.helpers.arrayElement(["Completed", "In Progress", "On Hold"]),
            budget: faker.number.int({ min: 500000, max: 10000000 }),
            client: faker.company.name(),
            achievements: Array.from({ length: faker.number.int({ min: 1, max: 3 }) }, () => faker.lorem.sentence()),
        };
    }),

    // --- Training Records (Array of Objects) ---
    training_records: Array.from({ length: faker.number.int({ min: 3, max: 10 }) }, () => ({
        course_name: faker.company.catchPhrase(),
        provider: faker.helpers.arrayElement(["Udemy", "Coursera", "edX", "Pluralsight", "LinkedIn Learning"]),
        completion_date: faker.date.past({ years: 3 }),
        certificate_id: faker.string.uuid(),
        score: faker.number.int({ min: 75, max: 100 }),
        duration_hours: faker.number.int({ min: 8, max: 70 }),
        category: faker.helpers.arrayElement(["Technical", "Leadership", "Communication", "Domain"]),
    })),

    // --- Performance Reviews (Array of Objects) ---
    performance_reviews: Array.from({ length: faker.number.int({ min: 2, max: 5 }) }, (v, i) => ({
        review_period: `Q${(i % 4) + 1} ${new Date().getFullYear() - Math.floor(i / 4)}`,
        rating: faker.number.int({ min: 3, max: 5 }),
        reviewer: faker.person.fullName(),
        comments: faker.lorem.paragraph(),
        goals_met: faker.number.int({ min: 70, max: 100 }),
        areas_of_improvement: Array.from({ length: faker.number.int({ min: 1, max: 2 }) }, () => faker.lorem.sentence()),
        strengths: Array.from({ length: faker.number.int({ min: 1, max: 3 }) }, () => faker.lorem.sentence()),
    })),
    
    // --- Leave History (Array of Objects) ---
    leave_history: Array.from({ length: faker.number.int({ min: 5, max: 10 }) }, () => {
        const startDate = faker.date.past({ years: 2 });
        return {
            leave_type: faker.helpers.arrayElement(leaveTypes),
            start_date: startDate,
            end_date: faker.date.soon({ days: faker.number.int({ min: 1, max: 10 }), refDate: startDate }),
            status: "Approved",
            reason: faker.lorem.sentence(),
            approver: faker.person.fullName(),
        };
    }),

    // --- Awards and Recognition (Array of Objects) ---
    awards_recognition: Array.from({ length: faker.number.int({ min: 1, max: 4 }) }, () => ({
        award_name: faker.company.catchPhrase(),
        date_received: faker.date.past({ years: 4 }),
        description: faker.lorem.paragraph(2),
        category: faker.helpers.arrayElement(["Innovation", "Leadership", "Team Player", "Customer Excellence"]),
    })),

    // --- Timestamps ---
    created_at: faker.date.past({ years: 5 }),
    updated_at: faker.date.recent({ days: 90 }),
  };
}

// ==============================================================================
//                                API ENDPOINTS
// ==============================================================================

// ---- TEST LOGIC FIX: Endpoint to provide valid IDs for the k6 script ----
// This endpoint allows the k6 setup function to fetch a list of employee IDs
// that are guaranteed to exist, eliminating 404 errors in the read test.
app.get("/get-all-ids", async (req, res) => {
  try {
    const cursor = profiles_large.find({}, { projection: { employee_id: 1, _id: 0 } });
    const docs = await cursor.toArray();
    const ids = docs.map(d => d.employee_id);
    res.json(ids);
  } catch (err) {
    console.error("Error fetching all IDs:", err);
    res.status(500).json({ error: err.message });
  }
});


// ---- Single Write ----
app.post("/write", async (req, res) => {
  try {
    const id = faker.number.int({ min: 2552000, max: 9552000 });
    const doc = generateProfileLarge(id);
    console.log(`Attempting to insert document with employee_id: ${id}`);
    const result = await profiles_large.insertOne(doc);
    console.log(`Successfully inserted document with _id: ${result.insertedId}`);
    res.json({ 
      insertedId: result.insertedId, 
      employee_id: id,
      success: true
    });
  } catch (err) {
    console.error("Error in /write endpoint:", err); 
    res.status(500).json({ 
      error: err.message,
      success: false
    });
  }
});

// ---- Bulk Write ----
app.post("/bulkwrite", async (req, res) => {
  try {
    const batchSize = parseInt(req.query.batchSize) || 10;
    let docs = [];
    const usedIds = new Set(); // Track used IDs to prevent duplicates
    
    for (let i = 0; i < batchSize; i++) {
      let id;
      // Generate unique ID for this batch
      do {
        id = faker.number.int({ min: 2552000, max: 9552000 });
      } while (usedIds.has(id));
      
      usedIds.add(id);
      docs.push(generateProfileLarge(id));
    }
    
    console.log(`Attempting to insert ${docs.length} documents into profiles_large collection`);
    const result = await profiles_large.insertMany(docs, { ordered: false });
    console.log(`Successfully inserted ${result.insertedCount} documents`);
    res.json({ 
      insertedCount: result.insertedCount,
      success: true,
      batchSize: batchSize
    });
  } catch (err) {
    console.error("Error in /bulkwrite endpoint:", err);
    res.status(500).json({ 
      error: err.message,
      success: false
    });
  }
});

// ---- Point Read ----
app.get("/find", async (req, res) => {
  try {
    const doc = await profiles_large.findOne({"certifications.name": {$in: ["Iterate E-Business Communities","Extend 24/7 Functionalities"]}});
    if (!doc) return res.status(404).json({ error: "Not found" });
    res.json(doc);
  } catch (err) {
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
        // 3. Execute the aggregation pipeline on the 'profiles_large' collection
        //    The .aggregate() method takes the array of stages directly.
        const results = await profiles_large.aggregate(pipeline).toArray();
        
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
    profiles_large = db.collection("profiles_large");
    app.listen(3001, () =>
      console.log("🚀 Mongo API running on http://localhost:3001")
    );
  } catch (err) {
    console.error("❌ Mongo connection error:", err);
    process.exit(1);
  }
}

start();


