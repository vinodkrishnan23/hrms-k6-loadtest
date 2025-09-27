import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Counter } from 'k6/metrics';

// Custom metrics for error tracking
export let httpErrorsByType = new Counter('http_errors_by_type');
export let httpTimeouts = new Counter('http_timeouts');
export let httpConnectionErrors = new Counter('http_connection_errors');
export let httpServerErrors = new Counter('http_server_errors');
export let httpClientErrors = new Counter('http_client_errors');

// Custom metrics for READ operations
export let empreadLatency = new Trend('empread_latency');
export let profilesReadLatency = new Trend('profiles_read_latency');
export let empesrqueryLatency = new Trend('empesr_query_latency');
export let profilesesrAggQueryLatency = new Trend('profilesesr_agg_query_latency');
export let attendanceesrReadLatency = new Trend('attendanceesr_read_latency');
export let employeeJoinAggQueryLatency = new Trend('employeejoin_agg_query_latency');
export let empcomplexAggQueryLatency = new Trend('empcomplex_agg_query_latency');
export let attendancecomplexAggQueryLatency = new Trend('attendancecomplex_agg_query_latency');

// Custom metrics for WRITE operations
export let empwriteLatency = new Trend('emp_write_latency');
export let empbulkWriteLatency = new Trend('emp_bulk_write_latency');
export let empbulkUpdateLatency = new Trend('emp_bulk_update_latency');
export let profilesWriteLatency = new Trend('profiles_write_latency');

// Read configuration from environment variables
const VUS = (__ENV.VUS !== undefined && __ENV.VUS !== "") ? parseInt(__ENV.VUS) : 1000;
const DURATION = __ENV.DURATION || '300s';
const BATCH_SIZE = (__ENV.BATCH_SIZE !== undefined && __ENV.BATCH_SIZE !== "") ? parseInt(__ENV.BATCH_SIZE) : 10;

// Individual filenames for each aggregation type
const FILENAME_PROFILEESRAGG = __ENV.FILENAME_PROFILEESRAGG || 'profileesr_agg';
const FILENAME_EMPLOYEEJOIAGG = __ENV.FILENAME_EMPLOYEEJOIAGG || 'employee_join_agg';
const FILENAME_EMPCOMPLEXAGG = __ENV.FILENAME_EMPCOMPLEXAGG || 'employee_complex_agg';
const FILENAME_ATTENDANCECOMPLEXAGG = __ENV.FILENAME_ATTENDANCECOMPLEXAGG || 'attendance_complex_agg';

// Weight parameters (percentages) - READ operations
const WEIGHT_EMPREADTEST = (__ENV.WEIGHT_EMPREADTEST !== undefined && __ENV.WEIGHT_EMPREADTEST !== "") ? parseInt(__ENV.WEIGHT_EMPREADTEST) : 10;
const WEIGHT_PROFILEREADTEST = (__ENV.WEIGHT_PROFILEREADTEST !== undefined && __ENV.WEIGHT_PROFILEREADTEST !== "") ? parseInt(__ENV.WEIGHT_PROFILEREADTEST) : 10;
const WEIGHT_EMPESRQUERY = (__ENV.WEIGHT_EMPESRQUERY !== undefined && __ENV.WEIGHT_EMPESRQUERY !== "") ? parseInt(__ENV.WEIGHT_EMPESRQUERY) : 8;
const WEIGHT_PROFILEESRAGGQUERY = (__ENV.WEIGHT_PROFILEESRAGGQUERY !== undefined && __ENV.WEIGHT_PROFILEESRAGGQUERY !== "") ? parseInt(__ENV.WEIGHT_PROFILEESRAGGQUERY) : 12;
const WEIGHT_ATTENDANCEESRREAD = (__ENV.WEIGHT_ATTENDANCEESRREAD !== undefined && __ENV.WEIGHT_ATTENDANCEESRREAD !== "") ? parseInt(__ENV.WEIGHT_ATTENDANCEESRREAD) : 8;
const WEIGHT_EMPLOYEEJOINAGGQUERY = (__ENV.WEIGHT_EMPLOYEEJOINAGGQUERY !== undefined && __ENV.WEIGHT_EMPLOYEEJOINAGGQUERY !== "") ? parseInt(__ENV.WEIGHT_EMPLOYEEJOINAGGQUERY) : 12;
const WEIGHT_EMPCOMPLEXAGGQUERY = (__ENV.WEIGHT_EMPCOMPLEXAGGQUERY !== undefined && __ENV.WEIGHT_EMPCOMPLEXAGGQUERY !== "") ? parseInt(__ENV.WEIGHT_EMPCOMPLEXAGGQUERY) : 8;
const WEIGHT_ATTENDANCECOMPLEXAGGQUERY = (__ENV.WEIGHT_ATTENDANCECOMPLEXAGGQUERY !== undefined && __ENV.WEIGHT_ATTENDANCECOMPLEXAGGQUERY !== "") ? parseInt(__ENV.WEIGHT_ATTENDANCECOMPLEXAGGQUERY) : 7;

// Weight parameters (percentages) - WRITE operations
const WEIGHT_EMPLOYEEEWRITES = (__ENV.WEIGHT_EMPLOYEEEWRITES !== undefined && __ENV.WEIGHT_EMPLOYEEEWRITES !== "") ? parseInt(__ENV.WEIGHT_EMPLOYEEEWRITES) : 8;
const WEIGHT_EMPLOYEEEBULKWRITE = (__ENV.WEIGHT_EMPLOYEEEBULKWRITE !== undefined && __ENV.WEIGHT_EMPLOYEEEBULKWRITE !== "") ? parseInt(__ENV.WEIGHT_EMPLOYEEEBULKWRITE) : 6;
const WEIGHT_EMPLOYEEEBULKUPDATE = (__ENV.WEIGHT_EMPLOYEEEBULKUPDATE !== undefined && __ENV.WEIGHT_EMPLOYEEEBULKUPDATE !== "") ? parseInt(__ENV.WEIGHT_EMPLOYEEEBULKUPDATE) : 6;
const WEIGHT_PROFILEWRITES = (__ENV.WEIGHT_PROFILEWRITES !== undefined && __ENV.WEIGHT_PROFILEWRITES !== "") ? parseInt(__ENV.WEIGHT_PROFILEWRITES) : 5;

// Load pipelines from files at initialization time for each aggquery test type
let PIPELINE_PROFILEESRAGG, PIPELINE_EMPLOYEEJOIAGG, PIPELINE_EMPCOMPLEXAGG, PIPELINE_ATTENDANCECOMPLEXAGG;

// Default pipeline for fallback
const DEFAULT_PIPELINE = [
  { $match: { job_title: "Software Engineer" } },
  { $group: { _id: "$department_id", avg_salary: { $avg: "$salary_inr" } } }
];

// Load Profile ESR Aggregation pipeline
if (WEIGHT_PROFILEESRAGGQUERY > 0) {
  try {
    const pipelineContent = open(`./aggquery/${FILENAME_PROFILEESRAGG}.mongodb`);
    PIPELINE_PROFILEESRAGG = JSON.parse(pipelineContent);
    console.log(`✅ Loaded Profile ESR Agg pipeline from ./aggquery/${FILENAME_PROFILEESRAGG}.mongodb`);
  } catch (error) {
    console.warn(`⚠️  Could not load ./aggquery/${FILENAME_PROFILEESRAGG}.mongodb, using default pipeline:`, error);
    PIPELINE_PROFILEESRAGG = DEFAULT_PIPELINE;
  }
}

// Load Employee Join Aggregation pipeline
if (WEIGHT_EMPLOYEEJOINAGGQUERY > 0) {
  try {
    const pipelineContent = open(`./aggquery/${FILENAME_EMPLOYEEJOIAGG}.mongodb`);
    PIPELINE_EMPLOYEEJOIAGG = JSON.parse(pipelineContent);
    console.log(`✅ Loaded Employee Join Agg pipeline from ./aggquery/${FILENAME_EMPLOYEEJOIAGG}.mongodb`);
  } catch (error) {
    console.warn(`⚠️  Could not load ./aggquery/${FILENAME_EMPLOYEEJOIAGG}.mongodb, using default pipeline:`, error);
    PIPELINE_EMPLOYEEJOIAGG = DEFAULT_PIPELINE;
  }
}

// Load Employee Complex Aggregation pipeline
if (WEIGHT_EMPCOMPLEXAGGQUERY > 0) {
  try {
    const pipelineContent = open(`./aggquery/${FILENAME_EMPCOMPLEXAGG}.mongodb`);
    PIPELINE_EMPCOMPLEXAGG = JSON.parse(pipelineContent);
    console.log(`✅ Loaded Employee Complex Agg pipeline from ./aggquery/${FILENAME_EMPCOMPLEXAGG}.mongodb`);
  } catch (error) {
    console.warn(`⚠️  Could not load ./aggquery/${FILENAME_EMPCOMPLEXAGG}.mongodb, using default pipeline:`, error);
    PIPELINE_EMPCOMPLEXAGG = DEFAULT_PIPELINE;
  }
}

// Load Attendance Complex Aggregation pipeline
if (WEIGHT_ATTENDANCECOMPLEXAGGQUERY > 0) {
  try {
    const pipelineContent = open(`./aggquery/${FILENAME_ATTENDANCECOMPLEXAGG}.mongodb`);
    PIPELINE_ATTENDANCECOMPLEXAGG = JSON.parse(pipelineContent);
    console.log(`✅ Loaded Attendance Complex Agg pipeline from ./aggquery/${FILENAME_ATTENDANCECOMPLEXAGG}.mongodb`);
  } catch (error) {
    console.warn(`⚠️  Could not load ./aggquery/${FILENAME_ATTENDANCECOMPLEXAGG}.mongodb, using default pipeline:`, error);
    PIPELINE_ATTENDANCECOMPLEXAGG = DEFAULT_PIPELINE;
  }
}

// Function to create weighted array based on VU distribution
function createWeightedArray(weights, testTypeNames, totalVUs) {
  const testTypes = [];
  const totalWeight = weights.reduce((sum, weight) => sum + weight, 0);
  
  if (totalWeight === 0) {
    console.error("Error: Total weight cannot be zero");
    return [];
  }
  
  weights.forEach((weight, index) => {
    const vusForThisTest = Math.round((weight / totalWeight) * totalVUs);
    const testType = testTypeNames[index];
    for (let i = 0; i < vusForThisTest; i++) {
      testTypes.push(testType);
    }
  });
  
  // Handle rounding issues by filling remaining slots with highest weight test type
  const maxWeightIndex = weights.indexOf(Math.max(...weights));
  const fallbackTestType = testTypeNames[maxWeightIndex];
  
  while (testTypes.length < totalVUs) {
    testTypes.push(fallbackTestType);
  }
  
  // Trim if we have too many due to rounding
  return testTypes.slice(0, totalVUs);
}

// Create the weighted test type array with all 12 test types
const WEIGHTS = [
  // READ operations (8 types)
  WEIGHT_EMPREADTEST, WEIGHT_PROFILEREADTEST, WEIGHT_EMPESRQUERY, WEIGHT_PROFILEESRAGGQUERY,
  WEIGHT_ATTENDANCEESRREAD, WEIGHT_EMPLOYEEJOINAGGQUERY, WEIGHT_EMPCOMPLEXAGGQUERY, WEIGHT_ATTENDANCECOMPLEXAGGQUERY,
  // WRITE operations (4 types)
  WEIGHT_EMPLOYEEEWRITES, WEIGHT_EMPLOYEEEBULKWRITE, WEIGHT_EMPLOYEEEBULKUPDATE, WEIGHT_PROFILEWRITES
];

const TEST_TYPE_NAMES = [
  // READ operations
  'empreadtest', 'profilereadtest', 'empesrquery', 'profileesraggquery',
  'attendanceesrread', 'employeejoinaggquery', 'empcomplexaggquery', 'attendancecomplexaggquery',
  // WRITE operations
  'employeeewrites', 'employeeebulkwrite', 'employeeebulkupdate', 'profilewrites'
];

const WEIGHTED_TEST_TYPES = createWeightedArray(WEIGHTS, TEST_TYPE_NAMES, VUS);

// Helper function to categorize and log HTTP failures
function logHttpFailure(response, operation, context = '') {
  if (response.status === 0) {
    // Network/connection errors
    httpConnectionErrors.add(1);
    httpErrorsByType.add(1, { error_type: 'connection_timeout', operation: operation });
    console.error(`🔌 CONNECTION ERROR [${operation}] ${context}: Network timeout or connection refused`);
    return 'connection_error';
  } else if (response.status >= 500) {
    // Server errors (5xx)
    httpServerErrors.add(1);
    httpErrorsByType.add(1, { error_type: 'server_error', operation: operation, status: response.status });
    console.error(`🔥 SERVER ERROR [${operation}] ${context}: HTTP ${response.status} - ${response.body?.substring(0, 200)}...`);
    return 'server_error';
  } else if (response.status >= 400) {
    // Client errors (4xx)
    httpClientErrors.add(1);
    httpErrorsByType.add(1, { error_type: 'client_error', operation: operation, status: response.status });
    console.error(`⚠️  CLIENT ERROR [${operation}] ${context}: HTTP ${response.status} - ${response.body?.substring(0, 200)}...`);
    return 'client_error';
  } else if (response.timings.duration > 30000) {
    // Slow responses (but successful)
    httpTimeouts.add(1);
    httpErrorsByType.add(1, { error_type: 'slow_response', operation: operation });
    console.warn(`🐌 SLOW RESPONSE [${operation}] ${context}: ${response.timings.duration}ms - Status: ${response.status}`);
    return 'slow_response';
  }
  return 'success';
}

// K6 options with timeout configuration
export let options = {
  vus: VUS,
  duration: DURATION,
  // Global timeout settings for all HTTP requests
  http: {
    timeout: '30s',           // Maximum time for HTTP requests
    responseTimeout: '25s',   // Maximum time waiting for response
    connectTimeout: '10s',    // Maximum time for connection establishment
  },
  // Thresholds for performance monitoring
  thresholds: {
    'http_req_duration': ['p(95)<10000'], // 95% of requests should be under 10s
    'http_req_failed': ['rate<0.1'],      // Less than 10% of requests should fail
  },
};

// Setup function to validate connectivity before starting the test
export function setup() {
  console.log('🔍 Pre-flight checks...');
  
  // Test connectivity to all services
  const services = [
    //{ name: 'Employee Service', url: 'http://localhost:3000/get-all-ids' },
    { name: 'Profile Service', url: 'http://localhost:3001/find' },
    { name: 'Attendance Service', url: 'http://localhost:3002/find' }
  ];
  
  for (let service of services) {
    try {
      let res = http.get(service.url, { timeout: '10s' });
      if (res.status === 200 || res.status === 404) {
        console.log(`✅ ${service.name} is responding (${res.timings.duration}ms)`);
      } else {
        console.warn(`⚠️  ${service.name} returned status ${res.status}`);
      }
    } catch (error) {
      console.error(`❌ ${service.name} is not reachable: ${error}`);
    }
  }
  
  // Test the problematic ESR endpoint specifically
  try {
    console.log('🧪 Testing ESR endpoint...');
    let res = http.get('http://localhost:3000/query/esr', { timeout: '30s' });
    if (res.status === 200) {
      console.log(`✅ ESR endpoint is working (${res.timings.duration}ms)`);
      try {
        const data = JSON.parse(res.body);
        console.log(`📊 ESR endpoint returned ${Array.isArray(data) ? data.length : 'unknown'} results`);
      } catch (e) {
        console.log('📊 ESR endpoint returned non-JSON response');
      }
    } else {
      console.error(`❌ ESR endpoint failed with status ${res.status}: ${res.body}`);
    }
  } catch (error) {
    console.error(`❌ ESR endpoint test failed: ${error}`);
  }
  
  console.log('🚀 Starting load test...');
  return {};
}

// Log the distribution for debugging
console.log(`🎯 Weighted TestSet Mixed (Reads + Writes) Distribution:`);
console.log(`   📊 Total VUs: ${VUS}`);
console.log(`   ⏱️  Duration: ${DURATION}`);
console.log(`   📐 Batch Size (for bulk ops): ${BATCH_SIZE}`);
console.log(`🔍 READ Operations:`);
console.log(`   📖 Employee Reads:              ${WEIGHT_EMPREADTEST}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'empreadtest').length} VUs)`);
console.log(`   👤 Profile Reads:               ${WEIGHT_PROFILEREADTEST}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'profilereadtest').length} VUs)`);
console.log(`   🔎 Employee ESR Query:          ${WEIGHT_EMPESRQUERY}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'empesrquery').length} VUs)`);
console.log(`   🔍 Profile ESR Agg Query:       ${WEIGHT_PROFILEESRAGGQUERY}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'profileesraggquery').length} VUs)`);
console.log(`   📅 Attendance ESR Read:         ${WEIGHT_ATTENDANCEESRREAD}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'attendanceesrread').length} VUs)`);
console.log(`   🔗 Employee Join Agg Query:     ${WEIGHT_EMPLOYEEJOINAGGQUERY}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'employeejoinaggquery').length} VUs)`);
console.log(`   🧮 Employee Complex Agg:        ${WEIGHT_EMPCOMPLEXAGGQUERY}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'empcomplexaggquery').length} VUs)`);
console.log(`   📊 Attendance Complex Agg:      ${WEIGHT_ATTENDANCECOMPLEXAGGQUERY}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'attendancecomplexaggquery').length} VUs)`);
console.log(`✍️  WRITE Operations:`);
console.log(`   ✏️  Employee Writes:             ${WEIGHT_EMPLOYEEEWRITES}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'employeeewrites').length} VUs)`);
console.log(`   📦 Employee Bulk Write:         ${WEIGHT_EMPLOYEEEBULKWRITE}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'employeeebulkwrite').length} VUs)`);
console.log(`   🔄 Employee Bulk Update:        ${WEIGHT_EMPLOYEEEBULKUPDATE}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'employeeebulkupdate').length} VUs)`);
console.log(`   👥 Profile Writes:              ${WEIGHT_PROFILEWRITES}% (${WEIGHTED_TEST_TYPES.filter(t => t === 'profilewrites').length} VUs)`);

// Log pipeline filenames for aggregation tests that have weight > 0
if (WEIGHT_PROFILEESRAGGQUERY > 0) {
  console.log(`   📋 Profile ESR Agg Pipeline: ${FILENAME_PROFILEESRAGG}.mongodb`);
}
if (WEIGHT_EMPLOYEEJOINAGGQUERY > 0) {
  console.log(`   📋 Employee Join Agg Pipeline: ${FILENAME_EMPLOYEEJOIAGG}.mongodb`);
}
if (WEIGHT_EMPCOMPLEXAGGQUERY > 0) {
  console.log(`   📋 Employee Complex Agg Pipeline: ${FILENAME_EMPCOMPLEXAGG}.mongodb`);
}
if (WEIGHT_ATTENDANCECOMPLEXAGGQUERY > 0) {
  console.log(`   📋 Attendance Complex Agg Pipeline: ${FILENAME_ATTENDANCECOMPLEXAGG}.mongodb`);
}

export default function () {
  // Determine test type for this VU based on its ID
  // __VU is 1-indexed, so we subtract 1 to get 0-indexed array position
  const vuIndex = (__VU - 1) % WEIGHTED_TEST_TYPES.length;
  const testType = WEIGHTED_TEST_TYPES[vuIndex];

  switch (testType) {
    // READ operations
    case 'empreadtest':
      {
        let empId = Math.floor(Math.random() * (200001 - 100001 + 1)) + 100001;
        let res = http.get(`http://localhost:3000/find/${empId}`, {
          timeout: '20s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_read', `ID: ${empId}`);
        
        empreadLatency.add(res.timings.duration);
        check(res, { 
          'employee read status is 200 or 404': (r) => r.status === 200 || r.status === 404,
          'employee read response time < 10s': (r) => r.timings.duration < 10000,
        });
      }
      break;
    
    case 'profilereadtest':
      {
        let res = http.get(`http://localhost:3001/find`, {
          timeout: '20s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'profile_read', 'All profiles');
        
        profilesReadLatency.add(res.timings.duration);
        check(res, { 
          'profile read status is 200 or 404': (r) => r.status === 200 || r.status === 404,
          'profile read response time < 10s': (r) => r.timings.duration < 10000,
        });
      }
      break;

    case 'empesrquery':
      {
        let res = http.get('http://localhost:3000/query/esr', {
          timeout: '30s', // Longer timeout for complex queries
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_esr_query', 'ESR endpoint');
        
        empesrqueryLatency.add(res.timings.duration);
        check(res, { 
          'ESR query status is 200': (r) => r.status === 200,
          'ESR query response time < 30s': (r) => r.timings.duration < 30000,
        });
      }
      break;

    case 'profileesraggquery':
      {
        let res = http.post('http://localhost:3001/aggregate', JSON.stringify({
          pipeline: PIPELINE_PROFILEESRAGG
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '30s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'profile_esr_agg', 'Profile aggregation');
        
        profilesesrAggQueryLatency.add(res.timings.duration);
        check(res, { 
          'Profile ESR aggregation query status is 200': (r) => r.status === 200,
          'Profile ESR agg response time < 30s': (r) => r.timings.duration < 30000,
        });
      }
      break;

    case 'attendanceesrread':
      {
        let res = http.get(`http://localhost:3002/find`, {
          timeout: '20s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'attendance_read', 'Attendance data');
        
        attendanceesrReadLatency.add(res.timings.duration);
        check(res, { 
          'attendance ESR read status is 200 or 404': (r) => r.status === 200 || r.status === 404,
          'attendance ESR read response time < 10s': (r) => r.timings.duration < 10000,
        });
      }
      break;

    case 'employeejoinaggquery':
      {
        let res = http.post('http://localhost:3000/aggregate', JSON.stringify({
          pipeline: PIPELINE_EMPLOYEEJOIAGG
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '30s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_join_agg', 'Employee join aggregation');
        
        employeeJoinAggQueryLatency.add(res.timings.duration);
        check(res, { 
          'Employee join aggregation query status is 200': (r) => r.status === 200,
          'Employee join agg response time < 30s': (r) => r.timings.duration < 30000,
        });
      }
      break;

    case 'empcomplexaggquery':
      {
        let res = http.post('http://localhost:3000/aggregate', JSON.stringify({
          pipeline: PIPELINE_EMPCOMPLEXAGG
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '30s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_complex_agg', 'Employee complex aggregation');
        
        empcomplexAggQueryLatency.add(res.timings.duration);
        check(res, { 
          'Employee complex aggregation query status is 200': (r) => r.status === 200,
          'Employee complex agg response time < 30s': (r) => r.timings.duration < 30000,
        });
      }
      break;

    case 'attendancecomplexaggquery':
      {
        let res = http.post('http://localhost:3002/aggregate', JSON.stringify({
          pipeline: PIPELINE_ATTENDANCECOMPLEXAGG
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '30s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'attendance_complex_agg', 'Attendance complex aggregation');
        
        attendancecomplexAggQueryLatency.add(res.timings.duration);
        check(res, { 
          'Attendance complex aggregation query status is 200': (r) => r.status === 200,
          'Attendance complex agg response time < 30s': (r) => r.timings.duration < 30000,
        });
      }
      break;

    // WRITE operations
    case 'employeeewrites':
      {
        let res = http.post('http://localhost:3000/write', JSON.stringify({
          vu_id: __VU
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '20s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_write', `VU: ${__VU}`);
        
        empwriteLatency.add(res.timings.duration);
        check(res, { 
          'employee write status is 200': (r) => r.status === 200,
          'employee write response time < 15s': (r) => r.timings.duration < 15000,
        });
      }
      break;

    case 'employeeebulkwrite':
      {
        let res = http.post(`http://localhost:3000/bulkwrite?batchSize=${BATCH_SIZE}`, JSON.stringify({
          vu_id: __VU
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '60s', // Longer timeout for bulk operations
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_bulk_write', `VU: ${__VU}, Batch: ${BATCH_SIZE}`);
        
        empbulkWriteLatency.add(res.timings.duration);
        check(res, { 
          'employee bulk write status is 200': (r) => r.status === 200,
          'employee bulk write response time < 60s': (r) => r.timings.duration < 60000,
        });
      }
      break;

    case 'employeeebulkupdate':
      {
        let res = http.put(`http://localhost:3000/bulkupdate?batchSize=${BATCH_SIZE}`, null, { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '60s', // Longer timeout for bulk operations
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'emp_bulk_update', `Batch: ${BATCH_SIZE}`);
        
        empbulkUpdateLatency.add(res.timings.duration);
        check(res, { 
          'employee bulk update status is 200': (r) => r.status === 200,
          'employee bulk update response time < 60s': (r) => r.timings.duration < 60000,
        });
      }
      break;

    case 'profilewrites':
      {
        let res = http.post('http://localhost:3001/write', JSON.stringify({
          vu_id: __VU
        }), { 
          headers: { 'Content-Type': 'application/json' },
          timeout: '20s',
        });
        
        // Log any failures with detailed error info
        const errorType = logHttpFailure(res, 'profile_write', `VU: ${__VU}`);
        
        profilesWriteLatency.add(res.timings.duration);
        check(res, { 
          'profile write status is 200': (r) => r.status === 200,
          'profile write response time < 15s': (r) => r.timings.duration < 15000,
        });
      }
      break;

    default:
      console.error(`Unknown test type: ${testType}`);
      break;
  }

  // Add variable sleep time to avoid thundering herd effect
  // More aggressive operations (writes/complex queries) get longer sleep
  let sleepTime = 1;
  if (testType.includes('bulk') || testType.includes('complex') || testType.includes('agg')) {
    sleepTime = Math.random() * 2 + 1; // 1-3 seconds for heavy operations
  } else if (testType.includes('write')) {
    sleepTime = Math.random() * 1.5 + 0.5; // 0.5-2 seconds for writes
  } else {
    sleepTime = Math.random() * 1 + 0.5; // 0.5-1.5 seconds for reads
  }
  
  sleep(sleepTime);
}
