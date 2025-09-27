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
  maxPoolSize: 3000,      // Allow up to 1000 simultaneous connections, matching max VUs.
  waitQueueTimeoutMS: 5000,  // If the pool is full, a request will wait 5s before timing out.
  readPreference: "secondaryPreferred"
});

let employees;

// ---- Helper function to generate a mock employee document ----
function generateEmployee(id) {
  return {
    employee_id: id,
    employee_code: `EMP${id}`,
    first_name: faker.person.firstName(),
    last_name: faker.person.lastName(),
    email: `emp${id}@darwinbox.com`,
    phone_number: faker.phone.number(),
    job_title: faker.person.jobTitle(),
    job_description: faker.lorem.sentence(),
    department_id: faker.string.uuid(),
    manager_employee_id: null,
    hire_date: faker.date.past(),
    salary_inr: faker.number.int({ min: 300000, max: 8000000 }),
    employment_type: faker.helpers.arrayElement(["Full-time", "Part-time", "Contract"]),
    work_location: faker.location.city(),
    is_active: true,
    emergency_contact: {
      name: faker.person.fullName(),
      relationship: faker.helpers.arrayElement(["Sibling", "Spouse", "Friend"]),
      phone: faker.phone.number(),
      email: faker.internet.email(),
    },
    full_address: {
      street: faker.location.streetAddress(),
      city: faker.location.city(),
      state: faker.location.state(),
      pincode: faker.location.zipCode(),
      country: "India",
    },
    performance_rating: faker.number.int({ min: 1, max: 5 }),
    last_promotion_date: faker.date.past(),
    joining_bonus: faker.number.int({ min: 10000, max: 50000 }),
    benefits: {
      health_insurance: true,
      dental_insurance: faker.datatype.boolean(),
      life_insurance: faker.datatype.boolean(),
      retirement_plan: faker.datatype.boolean(),
      flexible_hours: faker.datatype.boolean(),
    },
    skills: faker.word.words(5).split(" "),
    created_at: new Date(),
    updated_at: new Date(),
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
    const cursor = employees.find({}, { projection: { employee_id: 1, _id: 0 } });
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
    // Create custom ID using epoch timestamp + VU ID
    const vuId = req.body.vu_id || 1; // Default to 1 if no VU ID provided
    const epochTimestamp = Date.now(); // Get current epoch timestamp in milliseconds
    const customId = parseInt(`${epochTimestamp}${vuId}`); // Concatenate and convert to number
    
    const doc = generateEmployee(customId);
    console.log(`Attempting to insert document with employee_id: ${customId}`);
    const result = await employees.insertOne(doc);
    res.json({ 
      insertedId: result.insertedId, 
      employee_id: customId,
      vu_id: vuId,
      timestamp: epochTimestamp
    });
    console.log(`Successfully inserted document with _id: ${result.insertedId}`);
  } catch (err) {
    console.error("Error in /write endpoint:", err);	  
    res.status(500).json({ error: err.message });
  }
});

// ---- Bulk Write ----
app.post("/bulkwrite", async (req, res) => {
  try {
    const batchSize = parseInt(req.query.batchSize) || 10;
    const vuId = req.body.vu_id || 1; // Default to 1 if no VU ID provided
    const baseTimestamp = Date.now(); // Get current epoch timestamp
    
    let docs = [];
    for (let i = 0; i < batchSize; i++) {
      // Create unique ID for each document using base timestamp + iteration + VU ID
      const customId = parseInt(`${baseTimestamp + i}${vuId}`);
      docs.push(generateEmployee(customId));
    }
    console.log(`Attempting to insert ${docs.length} documents into employees collection`);
    const result = await employees.insertMany(docs);
    console.log(`Successfully inserted ${result.insertedCount} documents`);
    res.json({ 
      insertedCount: result.insertedCount,
      vu_id: vuId,
      base_timestamp: baseTimestamp
    });
  } catch (err) {
    console.error("Error in /bulkwrite endpoint:", err);
    res.status(500).json({ error: err.message });
  }
});

// ---- Point Read ----
app.get("/find/:employee_id", async (req, res) => {
  try {
    const empId = parseInt(req.params.employee_id);
    const doc = await employees.findOne({ employee_id: empId });
    if (!doc) return res.status(404).json({ error: "Not found" });
    res.json(doc);
  } catch (err) {
    console.error("Error in /readtest endpoint:", err); 
    res.status(500).json({ error: err.message });
  }
});

// ---- Query by Job Title ----
const job_titles = ["Software Engineer", "Senior Developer", "Tech Lead", "Architect", "DevOps Engineer", "QA Engineer", "Marketing Manager", "Content Manager", "SEO Specialist", "Social Media Manager", "Strategy Consultant", "Business Strategist", "Planning Manager", "Research Director", "UX Designer", "UI Designer", "Graphic Designer", "Product Designer", "Facilities Manager", "Maintenance Coordinator", "Space Planner", "Safety Officer"];

app.get('/query/jobtitle', async (req, res) => {
    try {
        const randomTitle = faker.helpers.arrayElement(job_titles);
        const results = await employees.find({ job_title: randomTitle }).limit(10).toArray();
        res.json(results);
    } catch (err) {
	console.error("Error in /query/jobtitle endpoint:", err);
        res.status(500).json({ error: err.message });
    }
});


// ---- Single Update ----
const updatableFields = ["job_title", "salary_inr", "work_location", "employment_type"];

app.put("/update/:employee_id", async (req, res) => {
  try {
    const empId = parseInt(req.params.employee_id);
    const fieldToUpdate = faker.helpers.arrayElement(updatableFields);
    let newValue;
    switch (fieldToUpdate) {
      case "job_title": newValue = faker.person.jobTitle(); break;
      case "salary_inr": newValue = faker.number.int({ min: 300000, max: 8000000 }); break;
      case "work_location": newValue = faker.location.city(); break;
      case "employment_type": newValue = faker.helpers.arrayElement(["Full-time", "Part-time", "Contract"]); break;
    }
    const result = await employees.updateOne({ employee_id: empId }, { $set: { [fieldToUpdate]: newValue, updated_at: new Date() } });
    if (result.matchedCount === 0) return res.status(404).json({ error: "Employee not found" });
    res.json({ modifiedCount: result.modifiedCount });
  } catch (err) {
    console.error("Error in /update/employee_id endpoint:", err);
    res.status(500).json({ error: err.message });
  }
});

// ---- Bulk Update ----
app.put("/bulkupdate", async (req, res) => {
  try {
    const batchSize = parseInt(req.query.batchSize) || 10;
    const employeesToUpdate = await employees.aggregate([{ $sample: { size: batchSize } }]).toArray();
    if (employeesToUpdate.length === 0) return res.status(404).json({ error: "No employees found to update" });

    let bulkOps = employeesToUpdate.map((emp) => {
      const fieldToUpdate = faker.helpers.arrayElement(updatableFields);
      let newValue;
      switch (fieldToUpdate) {
        case "job_title": newValue = faker.person.jobTitle(); break;
        case "salary_inr": newValue = faker.number.int({ min: 300000, max: 8000000 }); break;
        case "work_location": newValue = faker.location.city(); break;
        case "employment_type": newValue = faker.helpers.arrayElement(["Full-time", "Part-time", "Contract"]); break;
      }
      return { updateOne: { filter: { employee_id: emp.employee_id }, update: { $set: { [fieldToUpdate]: newValue, updated_at: new Date() } } } };
    });

    const result = await employees.bulkWrite(bulkOps);
    res.json({ 
      matchedCount: result.matchedCount, 
      modifiedCount: result.modifiedCount
    });
  } catch (err) {
    console.error("Error in /bulkupdate endpoint:", err);
    res.status(500).json({ error: err.message });
  }
});

app.get('/query/esr', async (req, res) => {
    try {
	console.log("Employee - query ESR triggered")
        const query = {
            "employment_type": "Contractor",
            "emergency_contact.relationship": "Spouse",
            "full_address.state": "Haryana",
            "work_location": { $ne: "Gurugram Office" },
            "hire_date": {
                $gt: new Date("2015-09-20T00:00:00.000Z"),
                $lt: new Date("2020-09-25T00:00:00.000Z")
            }
        };
        const sortOptions = { "hire_date": 1 };
        const results = await employees.find(query).sort(sortOptions).limit(10).toArray();
	console.log("Employee - query ESR executed")
        res.json(results);
    } catch (err) {
        console.error("ESR query error:", err);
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
        // 3. Execute the aggregation pipeline on the 'employees' collection
        //    The .aggregate() method takes the array of stages directly.
        const results = await employees.aggregate(pipeline).toArray();
        
        // 4. Send the results back to the client
        res.json(results);

    } catch (err) {
        // 5. Handle any errors during the database operation
        console.error("Aggregation pipeline error: employee /aggregate endpoint", err);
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
    employees = db.collection("employees");
    app.listen(3000, () =>
      console.log("🚀 Mongo API running on http://localhost:3000")
    );
  } catch (err) {
    console.error("❌ Mongo connection error:", err);
    process.exit(1);
  }
}

start();
