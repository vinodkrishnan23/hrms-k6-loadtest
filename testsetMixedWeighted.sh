#!/bin/bash

# testsetMixedWeighted.sh - Comprehensive Mixed Workload Performance Testing
# Combines both READ and WRITE operations with weighted VU distribution
# Total: 12 test types (8 reads + 4 writes)

# ---- Default Values ----
VUS=1000
DURATION="300s"
BATCH_SIZE=10
MONGO_URI="ENTER YOUR ATLAS CONNECTION STRING FOR CAPTURING K6 STATS"

# Default filenames for aggregation pipelines
FILENAME_PROFILEESRAGG="profile_esrquery"
FILENAME_EMPLOYEEJOIAGG="employee_join"
FILENAME_EMPCOMPLEXAGG="employee_complex"
FILENAME_ATTENDANCECOMPLEXAGG="attendance_complex"

# Default weights for READ operations (8 types)
WEIGHT_EMPREADTEST=10
WEIGHT_PROFILEREADTEST=10
WEIGHT_EMPESRQUERY=8
WEIGHT_PROFILEESRAGGQUERY=12
WEIGHT_ATTENDANCEESRREAD=8
WEIGHT_EMPLOYEEJOINAGGQUERY=12
WEIGHT_EMPCOMPLEXAGGQUERY=8
WEIGHT_ATTENDANCECOMPLEXAGGQUERY=7

# Default weights for WRITE operations (4 types)
WEIGHT_EMPLOYEEEWRITES=8
WEIGHT_EMPLOYEEEBULKWRITE=6
WEIGHT_EMPLOYEEEBULKUPDATE=6
WEIGHT_PROFILEWRITES=5

# Function to show help
show_help() {
    echo "🎯 Weighted Mixed TestSet Performance Testing (Reads + Writes)"
    echo "================================================================"
    echo ""
    echo "DESCRIPTION:"
    echo "  Runs comprehensive mixed workload performance tests with weighted VU distribution."
    echo "  Combines 8 READ operations and 4 WRITE operations for realistic testing scenarios."
    echo "  Supports custom MongoDB aggregation pipeline files for complex queries."
    echo ""
    echo "USAGE:"
    echo "  $0 [OPTIONS]"
    echo ""
    echo "OPTIONS:"
    echo "  -v <number>      - Total Virtual Users (VUs). (Default: ${VUS})"
    echo "  -d <duration>    - Test duration (e.g., '300s', '5m', '1h'). (Default: ${DURATION})"
    echo "  -b <number>      - Batch size for bulk operations. (Default: ${BATCH_SIZE})"
    echo ""
    echo "AGGREGATION PIPELINE FILES:"
    echo "  -f1 <filename>   - Profile ESR Aggregation pipeline filename (without .mongodb extension). (Default: ${FILENAME_PROFILEESRAGG})"
    echo "  -f2 <filename>   - Employee Join Aggregation pipeline filename (without .mongodb extension). (Default: ${FILENAME_EMPLOYEEJOIAGG})"
    echo "  -f3 <filename>   - Employee Complex Aggregation pipeline filename (without .mongodb extension). (Default: ${FILENAME_EMPCOMPLEXAGG})"
    echo "  -f4 <filename>   - Attendance Complex Aggregation pipeline filename (without .mongodb extension). (Default: ${FILENAME_ATTENDANCECOMPLEXAGG})"
    echo ""
    echo "READ OPERATION WEIGHTS (percentages):"
    echo "  -e <percentage>  - Employee Read Weight. Percentage of VUs running employee read operations (port 3000). (Default: ${WEIGHT_EMPREADTEST}%)"
    echo "  -p <percentage>  - Profile Read Weight. Percentage of VUs running profile read operations (port 3001). (Default: ${WEIGHT_PROFILEREADTEST}%)"
    echo "  -s <percentage>  - Employee ESR Query Weight. Percentage of VUs running employee ESR query operations (port 3000). (Default: ${WEIGHT_EMPESRQUERY}%)"
    echo "  -r <percentage>  - Profile ESR Aggregation Query Weight. Percentage of VUs running profile ESR aggregation queries (port 3001). (Default: ${WEIGHT_PROFILEESRAGGQUERY}%)"
    echo "  -n <percentage>  - Attendance ESR Read Weight. Percentage of VUs running attendance ESR read operations (port 3002). (Default: ${WEIGHT_ATTENDANCEESRREAD}%)"
    echo "  -j <percentage>  - Employee Join Aggregation Query Weight. Percentage of VUs running employee join aggregation queries (port 3000). (Default: ${WEIGHT_EMPLOYEEJOINAGGQUERY}%)"
    echo "  -c <percentage>  - Employee Complex Aggregation Weight. Percentage of VUs running employee complex aggregation queries (port 3000). (Default: ${WEIGHT_EMPCOMPLEXAGGQUERY}%)"
    echo "  -a <percentage>  - Attendance Complex Aggregation Weight. Percentage of VUs running attendance complex aggregation queries (port 3002). (Default: ${WEIGHT_ATTENDANCECOMPLEXAGGQUERY}%)"
    echo ""
    echo "WRITE OPERATION WEIGHTS (percentages):"
    echo "  -w <percentage>  - Employee Write Weight. Percentage of VUs running employee write operations (port 3000). (Default: ${WEIGHT_EMPLOYEEEWRITES}%)"
    echo "  -B <percentage>  - Employee Bulk Write Weight. Percentage of VUs running employee bulk write operations (port 3000). (Default: ${WEIGHT_EMPLOYEEEBULKWRITE}%)"
    echo "  -U <percentage>  - Employee Bulk Update Weight. Percentage of VUs running employee bulk update operations (port 3000). (Default: ${WEIGHT_EMPLOYEEEBULKUPDATE}%)"
    echo "  -P <percentage>  - Profile Write Weight. Percentage of VUs running profile write operations (port 3001). (Default: ${WEIGHT_PROFILEWRITES}%)"
    echo ""
    echo "  -h, --help       - Show this help message."
    echo ""
    echo "WORKFLOW:"
    echo "  1. Employee Reads (port 3000): GET /find/\${empId} - Read individual employee records"
    echo "  2. Profile Reads (port 3001): GET /find - Read profile records"
    echo "  3. Employee ESR Query (port 3000): GET /query/esr - Employee ESR operations"
    echo "  4. Profile ESR Aggregation (port 3001): POST /aggregate - Uses pipeline: \${FILENAME_PROFILEESRAGG}.mongodb"
    echo "  5. Attendance ESR Read (port 3002): GET /find - Read attendance records"
    echo "  6. Employee Join Aggregation (port 3000): POST /aggregate - Uses pipeline: \${FILENAME_EMPLOYEEJOIAGG}.mongodb"
    echo "  7. Employee Complex Aggregation (port 3000): POST /aggregate - Uses pipeline: \${FILENAME_EMPCOMPLEXAGG}.mongodb"
    echo "  8. Attendance Complex Aggregation (port 3002): POST /aggregate - Uses pipeline: \${FILENAME_ATTENDANCECOMPLEXAGG}.mongodb"
    echo "  9. Employee Writes (port 3000): POST /write - Write individual employee records"
    echo "  10. Employee Bulk Write (port 3000): POST /bulkwrite?batchSize=\${BATCH_SIZE} - Bulk write operations"
    echo "  11. Employee Bulk Update (port 3000): PUT /bulkupdate?batchSize=\${BATCH_SIZE} - Bulk update operations"
    echo "  12. Profile Writes (port 3001): POST /write - Write profile records"
    echo ""
    echo "EXAMPLES:"
    echo "  # Balanced mixed workload with 1000 VUs"
    echo "  $0 -v 1000 -e 10 -p 10 -s 8 -r 12 -n 8 -j 12 -c 8 -a 7 -w 8 -B 6 -U 6 -P 5"
    echo ""
    echo "  # Read-heavy workload with custom duration and aggregation files"
    echo "  $0 -v 500 -e 15 -p 15 -s 10 -r 15 -n 10 -j 15 -c 10 -a 10 -w 0 -B 0 -U 0 -P 0 -d 5m -f1 custom_profile -f2 custom_joins"
    echo ""
    echo "  # Write-heavy workload with large batch operations"
    echo "  $0 -e 5 -p 5 -s 0 -r 0 -n 0 -j 0 -c 0 -a 0 -w 25 -B 30 -U 25 -P 10 -v 800 -b 50"
    echo ""
    echo "  # Complex aggregation focus with different pipeline files"
    echo "  $0 -v 1200 -e 5 -p 5 -s 5 -r 25 -n 5 -j 25 -c 20 -a 10 -w 0 -B 0 -U 0 -P 0 -f1 advanced_profile -f2 complex_joins -f3 deep_analytics -f4 attendance_insights"
    echo ""
    echo "  # Employee operations only (reads + writes)"
    echo "  $0 -e 40 -p 0 -s 20 -r 0 -n 0 -j 20 -c 20 -a 0 -w 0 -B 0 -U 0 -P 0 -v 1000"
    echo ""
    echo "  # Pure aggregation workload"
    echo "  $0 -e 0 -p 0 -s 0 -r 30 -n 0 -j 40 -c 20 -a 10 -w 0 -B 0 -U 0 -P 0 -v 600"
    echo ""
    echo "  # Mixed realistic workload"
    echo "  $0 -e 15 -p 10 -s 10 -r 10 -n 5 -j 10 -c 10 -a 5 -w 10 -B 5 -U 5 -P 5 -v 2000"
    echo ""
    echo "NOTES:"
    echo "  - All weight percentages should ideally add up to 100% for optimal distribution"
    echo "  - If weights don't add to 100%, VUs will be distributed proportionally"
    echo "  - Aggregation pipeline files should be placed in ./aggquery/ directory"
    echo "  - Results are automatically exported to MongoDB hrms.k6_stats collection"
    echo "  - Test logs and summaries are saved in ./run_logs/\${timestamp}/ directory"
}

# ---- Parse command line arguments ----
# Handle --help before getopts
for arg in "$@"; do
    if [[ "$arg" == "--help" ]]; then
        show_help
        exit 0
    fi
done

while getopts "v:d:b:f1:f2:f3:f4:e:p:s:r:n:j:c:a:w:B:U:P:h" opt; do
  case ${opt} in
    v ) VUS=$OPTARG ;;
    d ) DURATION=$OPTARG ;;
    b ) BATCH_SIZE=$OPTARG ;;
    f1 ) FILENAME_PROFILEESRAGG=$OPTARG ;;
    f2 ) FILENAME_EMPLOYEEJOIAGG=$OPTARG ;;
    f3 ) FILENAME_EMPCOMPLEXAGG=$OPTARG ;;
    f4 ) FILENAME_ATTENDANCECOMPLEXAGG=$OPTARG ;;
    e ) WEIGHT_EMPREADTEST=$OPTARG ;;
    p ) WEIGHT_PROFILEREADTEST=$OPTARG ;;
    s ) WEIGHT_EMPESRQUERY=$OPTARG ;;
    r ) WEIGHT_PROFILEESRAGGQUERY=$OPTARG ;;
    n ) WEIGHT_ATTENDANCEESRREAD=$OPTARG ;;
    j ) WEIGHT_EMPLOYEEJOINAGGQUERY=$OPTARG ;;
    c ) WEIGHT_EMPCOMPLEXAGGQUERY=$OPTARG ;;
    a ) WEIGHT_ATTENDANCECOMPLEXAGGQUERY=$OPTARG ;;
    w ) WEIGHT_EMPLOYEEEWRITES=$OPTARG ;;
    B ) WEIGHT_EMPLOYEEEBULKWRITE=$OPTARG ;;
    U ) WEIGHT_EMPLOYEEEBULKUPDATE=$OPTARG ;;
    P ) WEIGHT_PROFILEWRITES=$OPTARG ;;
    h ) show_help; exit 0 ;;
    \? ) echo "Invalid option: -$OPTARG" >&2; exit 1 ;;
  esac
done

# ---- Validate Weights ----
TOTAL_WEIGHT=$((WEIGHT_EMPREADTEST + WEIGHT_PROFILEREADTEST + WEIGHT_EMPESRQUERY + WEIGHT_PROFILEESRAGGQUERY + WEIGHT_ATTENDANCEESRREAD + WEIGHT_EMPLOYEEJOINAGGQUERY + WEIGHT_EMPCOMPLEXAGGQUERY + WEIGHT_ATTENDANCECOMPLEXAGGQUERY + WEIGHT_EMPLOYEEEWRITES + WEIGHT_EMPLOYEEEBULKWRITE + WEIGHT_EMPLOYEEEBULKUPDATE + WEIGHT_PROFILEWRITES))

if [[ $TOTAL_WEIGHT -eq 0 ]]; then
    echo "❌ Error: All weights cannot be zero. At least one test type must have weight > 0."
    echo "Run with -h or --help for usage examples."
    exit 1
fi

# ---- Calculate VU distribution ----
EMPREADTEST_VUS=$(( (WEIGHT_EMPREADTEST * VUS) / TOTAL_WEIGHT ))
PROFILEREADTEST_VUS=$(( (WEIGHT_PROFILEREADTEST * VUS) / TOTAL_WEIGHT ))
EMPESRQUERY_VUS=$(( (WEIGHT_EMPESRQUERY * VUS) / TOTAL_WEIGHT ))
PROFILEESRAGGQUERY_VUS=$(( (WEIGHT_PROFILEESRAGGQUERY * VUS) / TOTAL_WEIGHT ))
ATTENDANCEESRREAD_VUS=$(( (WEIGHT_ATTENDANCEESRREAD * VUS) / TOTAL_WEIGHT ))
EMPLOYEEJOINAGGQUERY_VUS=$(( (WEIGHT_EMPLOYEEJOINAGGQUERY * VUS) / TOTAL_WEIGHT ))
EMPCOMPLEXAGGQUERY_VUS=$(( (WEIGHT_EMPCOMPLEXAGGQUERY * VUS) / TOTAL_WEIGHT ))
ATTENDANCECOMPLEXAGGQUERY_VUS=$(( (WEIGHT_ATTENDANCECOMPLEXAGGQUERY * VUS) / TOTAL_WEIGHT ))
EMPLOYEEEWRITES_VUS=$(( (WEIGHT_EMPLOYEEEWRITES * VUS) / TOTAL_WEIGHT ))
EMPLOYEEEBULKWRITE_VUS=$(( (WEIGHT_EMPLOYEEEBULKWRITE * VUS) / TOTAL_WEIGHT ))
EMPLOYEEEBULKUPDATE_VUS=$(( (WEIGHT_EMPLOYEEEBULKUPDATE * VUS) / TOTAL_WEIGHT ))
PROFILEWRITES_VUS=$(( (WEIGHT_PROFILEWRITES * VUS) / TOTAL_WEIGHT ))

# Handle rounding by distributing remaining VUs to the test type with highest weight
ALLOCATED_VUS=$((EMPREADTEST_VUS + PROFILEREADTEST_VUS + EMPESRQUERY_VUS + PROFILEESRAGGQUERY_VUS + ATTENDANCEESRREAD_VUS + EMPLOYEEJOINAGGQUERY_VUS + EMPCOMPLEXAGGQUERY_VUS + ATTENDANCECOMPLEXAGGQUERY_VUS + EMPLOYEEEWRITES_VUS + EMPLOYEEEBULKWRITE_VUS + EMPLOYEEEBULKUPDATE_VUS + PROFILEWRITES_VUS))
REMAINING_VUS=$((VUS - ALLOCATED_VUS))

if [[ $REMAINING_VUS -gt 0 ]]; then
    # Find test type with maximum weight and add remaining VUs
    MAX_WEIGHT=0
    MAX_CATEGORY=""
    
    if [[ $WEIGHT_EMPREADTEST -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPREADTEST
        MAX_CATEGORY="EMPREADTEST"
    fi
    if [[ $WEIGHT_PROFILEREADTEST -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_PROFILEREADTEST
        MAX_CATEGORY="PROFILEREADTEST"
    fi
    if [[ $WEIGHT_EMPESRQUERY -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPESRQUERY
        MAX_CATEGORY="EMPESRQUERY"
    fi
    if [[ $WEIGHT_PROFILEESRAGGQUERY -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_PROFILEESRAGGQUERY
        MAX_CATEGORY="PROFILEESRAGGQUERY"
    fi
    if [[ $WEIGHT_ATTENDANCEESRREAD -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_ATTENDANCEESRREAD
        MAX_CATEGORY="ATTENDANCEESRREAD"
    fi
    if [[ $WEIGHT_EMPLOYEEJOINAGGQUERY -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPLOYEEJOINAGGQUERY
        MAX_CATEGORY="EMPLOYEEJOINAGGQUERY"
    fi
    if [[ $WEIGHT_EMPCOMPLEXAGGQUERY -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPCOMPLEXAGGQUERY
        MAX_CATEGORY="EMPCOMPLEXAGGQUERY"
    fi
    if [[ $WEIGHT_ATTENDANCECOMPLEXAGGQUERY -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_ATTENDANCECOMPLEXAGGQUERY
        MAX_CATEGORY="ATTENDANCECOMPLEXAGGQUERY"
    fi
    if [[ $WEIGHT_EMPLOYEEEWRITES -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPLOYEEEWRITES
        MAX_CATEGORY="EMPLOYEEEWRITES"
    fi
    if [[ $WEIGHT_EMPLOYEEEBULKWRITE -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPLOYEEEBULKWRITE
        MAX_CATEGORY="EMPLOYEEEBULKWRITE"
    fi
    if [[ $WEIGHT_EMPLOYEEEBULKUPDATE -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_EMPLOYEEEBULKUPDATE
        MAX_CATEGORY="EMPLOYEEEBULKUPDATE"
    fi
    if [[ $WEIGHT_PROFILEWRITES -gt $MAX_WEIGHT ]]; then
        MAX_WEIGHT=$WEIGHT_PROFILEWRITES
        MAX_CATEGORY="PROFILEWRITES"
    fi
    
    # Add remaining VUs to the category with maximum weight
    case "$MAX_CATEGORY" in
        "EMPREADTEST") EMPREADTEST_VUS=$((EMPREADTEST_VUS + REMAINING_VUS)) ;;
        "PROFILEREADTEST") PROFILEREADTEST_VUS=$((PROFILEREADTEST_VUS + REMAINING_VUS)) ;;
        "EMPESRQUERY") EMPESRQUERY_VUS=$((EMPESRQUERY_VUS + REMAINING_VUS)) ;;
        "PROFILEESRAGGQUERY") PROFILEESRAGGQUERY_VUS=$((PROFILEESRAGGQUERY_VUS + REMAINING_VUS)) ;;
        "ATTENDANCEESRREAD") ATTENDANCEESRREAD_VUS=$((ATTENDANCEESRREAD_VUS + REMAINING_VUS)) ;;
        "EMPLOYEEJOINAGGQUERY") EMPLOYEEJOINAGGQUERY_VUS=$((EMPLOYEEJOINAGGQUERY_VUS + REMAINING_VUS)) ;;
        "EMPCOMPLEXAGGQUERY") EMPCOMPLEXAGGQUERY_VUS=$((EMPCOMPLEXAGGQUERY_VUS + REMAINING_VUS)) ;;
        "ATTENDANCECOMPLEXAGGQUERY") ATTENDANCECOMPLEXAGGQUERY_VUS=$((ATTENDANCECOMPLEXAGGQUERY_VUS + REMAINING_VUS)) ;;
        "EMPLOYEEEWRITES") EMPLOYEEEWRITES_VUS=$((EMPLOYEEEWRITES_VUS + REMAINING_VUS)) ;;
        "EMPLOYEEEBULKWRITE") EMPLOYEEEBULKWRITE_VUS=$((EMPLOYEEEBULKWRITE_VUS + REMAINING_VUS)) ;;
        "EMPLOYEEEBULKUPDATE") EMPLOYEEEBULKUPDATE_VUS=$((EMPLOYEEEBULKUPDATE_VUS + REMAINING_VUS)) ;;
        "PROFILEWRITES") PROFILEWRITES_VUS=$((PROFILEWRITES_VUS + REMAINING_VUS)) ;;
    esac
fi

# ---- Create run_logs folder and unique run_id ----
RUN_ID=$(date +%Y%m%d_%H%M%S)
RUN_DIR="./run_logs/${RUN_ID}"
mkdir -p "$RUN_DIR"

# ---- Determine summary export file ----
SUMMARY_FILE="${RUN_DIR}/weighted-testset-mixed-summary_atlas.json"

# ---- Display test configuration ----
echo "🚀 Running weighted TestSet Mixed performance test..."
echo "   - Total VUs:                       $VUS"
echo "   - Duration:                        $DURATION"
echo "   - Batch Size (bulk ops):           $BATCH_SIZE"
echo "🔍 READ Operations:"
echo "   - Weight Employee Reads:           ${WEIGHT_EMPREADTEST}% (${EMPREADTEST_VUS} VUs)"
echo "   - Weight Profile Reads:            ${WEIGHT_PROFILEREADTEST}% (${PROFILEREADTEST_VUS} VUs)"
echo "   - Weight Employee ESR Query:       ${WEIGHT_EMPESRQUERY}% (${EMPESRQUERY_VUS} VUs)"
echo "   - Weight Profile ESR Agg:          ${WEIGHT_PROFILEESRAGGQUERY}% (${PROFILEESRAGGQUERY_VUS} VUs)"
echo "   - Weight Attendance ESR Read:      ${WEIGHT_ATTENDANCEESRREAD}% (${ATTENDANCEESRREAD_VUS} VUs)"
echo "   - Weight Employee Join Agg:        ${WEIGHT_EMPLOYEEJOINAGGQUERY}% (${EMPLOYEEJOINAGGQUERY_VUS} VUs)"
echo "   - Weight Employee Complex Agg:     ${WEIGHT_EMPCOMPLEXAGGQUERY}% (${EMPCOMPLEXAGGQUERY_VUS} VUs)"
echo "   - Weight Attendance Complex Agg:   ${WEIGHT_ATTENDANCECOMPLEXAGGQUERY}% (${ATTENDANCECOMPLEXAGGQUERY_VUS} VUs)"
echo "✍️  WRITE Operations:"
echo "   - Weight Employee Writes:          ${WEIGHT_EMPLOYEEEWRITES}% (${EMPLOYEEEWRITES_VUS} VUs)"
echo "   - Weight Employee Bulk Write:      ${WEIGHT_EMPLOYEEEBULKWRITE}% (${EMPLOYEEEBULKWRITE_VUS} VUs)"
echo "   - Weight Employee Bulk Update:     ${WEIGHT_EMPLOYEEEBULKUPDATE}% (${EMPLOYEEEBULKUPDATE_VUS} VUs)"
echo "   - Weight Profile Writes:           ${WEIGHT_PROFILEWRITES}% (${PROFILEWRITES_VUS} VUs)"

# Show pipeline files for active aggregation tests
TOTAL_AGG_WEIGHT=$((WEIGHT_PROFILEESRAGGQUERY + WEIGHT_EMPLOYEEJOINAGGQUERY + WEIGHT_EMPCOMPLEXAGGQUERY + WEIGHT_ATTENDANCECOMPLEXAGGQUERY))
if [[ $TOTAL_AGG_WEIGHT -gt 0 ]]; then
    echo "   - Pipeline Files:"
    if [[ $WEIGHT_PROFILEESRAGGQUERY -gt 0 ]]; then
        echo "     * Profile ESR Aggregation:       $FILENAME_PROFILEESRAGG.mongodb"
    fi
    if [[ $WEIGHT_EMPLOYEEJOINAGGQUERY -gt 0 ]]; then
        echo "     * Employee Join Aggregation:     $FILENAME_EMPLOYEEJOIAGG.mongodb"
    fi
    if [[ $WEIGHT_EMPCOMPLEXAGGQUERY -gt 0 ]]; then
        echo "     * Employee Complex Aggregation:  $FILENAME_EMPCOMPLEXAGG.mongodb"
    fi
    if [[ $WEIGHT_ATTENDANCECOMPLEXAGGQUERY -gt 0 ]]; then
        echo "     * Attendance Complex Aggregation: $FILENAME_ATTENDANCECOMPLEXAGG.mongodb"
    fi
fi
echo "----------------------------------------"

# ---- Run k6 with weighted configuration ----
VUS=$VUS \
DURATION=$DURATION \
BATCH_SIZE=$BATCH_SIZE \
FILENAME_PROFILEESRAGG=$FILENAME_PROFILEESRAGG \
FILENAME_EMPLOYEEJOIAGG=$FILENAME_EMPLOYEEJOIAGG \
FILENAME_EMPCOMPLEXAGG=$FILENAME_EMPCOMPLEXAGG \
FILENAME_ATTENDANCECOMPLEXAGG=$FILENAME_ATTENDANCECOMPLEXAGG \
WEIGHT_EMPREADTEST=$WEIGHT_EMPREADTEST \
WEIGHT_PROFILEREADTEST=$WEIGHT_PROFILEREADTEST \
WEIGHT_EMPESRQUERY=$WEIGHT_EMPESRQUERY \
WEIGHT_PROFILEESRAGGQUERY=$WEIGHT_PROFILEESRAGGQUERY \
WEIGHT_ATTENDANCEESRREAD=$WEIGHT_ATTENDANCEESRREAD \
WEIGHT_EMPLOYEEJOINAGGQUERY=$WEIGHT_EMPLOYEEJOINAGGQUERY \
WEIGHT_EMPCOMPLEXAGGQUERY=$WEIGHT_EMPCOMPLEXAGGQUERY \
WEIGHT_ATTENDANCECOMPLEXAGGQUERY=$WEIGHT_ATTENDANCECOMPLEXAGGQUERY \
WEIGHT_EMPLOYEEEWRITES=$WEIGHT_EMPLOYEEEWRITES \
WEIGHT_EMPLOYEEEBULKWRITE=$WEIGHT_EMPLOYEEEBULKWRITE \
WEIGHT_EMPLOYEEEBULKUPDATE=$WEIGHT_EMPLOYEEEBULKUPDATE \
WEIGHT_PROFILEWRITES=$WEIGHT_PROFILEWRITES \
k6 run \
    --summary-trend-stats "min,avg,med,max,p(90),p(95),p(99)" \
    --summary-export="$SUMMARY_FILE" \
    testsetMixedWeighted.js

# ---- Add metadata to JSON and import into MongoDB ----
TMP_FILE="${RUN_DIR}/tmp_summary.json"

jq --arg run_id "$RUN_ID" \
   --arg test_type "weighted_testset_mixed" \
   --argjson vus "$VUS" \
   --arg duration "$DURATION" \
   --argjson batch_size "$BATCH_SIZE" \
   --arg filename_profileesragg "$FILENAME_PROFILEESRAGG" \
   --arg filename_employeejoiagg "$FILENAME_EMPLOYEEJOIAGG" \
   --arg filename_empcomplexagg "$FILENAME_EMPCOMPLEXAGG" \
   --arg filename_attendancecomplexagg "$FILENAME_ATTENDANCECOMPLEXAGG" \
   --arg endpoint_name "mixed_operations" \
   --argjson weight_empreadtest "$WEIGHT_EMPREADTEST" \
   --argjson weight_profilereadtest "$WEIGHT_PROFILEREADTEST" \
   --argjson weight_empesrquery "$WEIGHT_EMPESRQUERY" \
   --argjson weight_profileesraggquery "$WEIGHT_PROFILEESRAGGQUERY" \
   --argjson weight_attendanceesrread "$WEIGHT_ATTENDANCEESRREAD" \
   --argjson weight_employeejoinaggquery "$WEIGHT_EMPLOYEEJOINAGGQUERY" \
   --argjson weight_empcomplexaggquery "$WEIGHT_EMPCOMPLEXAGGQUERY" \
   --argjson weight_attendancecomplexaggquery "$WEIGHT_ATTENDANCECOMPLEXAGGQUERY" \
   --argjson weight_employeeewrites "$WEIGHT_EMPLOYEEEWRITES" \
   --argjson weight_employeeebulkwrite "$WEIGHT_EMPLOYEEEBULKWRITE" \
   --argjson weight_employeeebulkupdate "$WEIGHT_EMPLOYEEEBULKUPDATE" \
   --argjson weight_profilewrites "$WEIGHT_PROFILEWRITES" \
   --argjson empreadtest_vus "$EMPREADTEST_VUS" \
   --argjson profilereadtest_vus "$PROFILEREADTEST_VUS" \
   --argjson empesrquery_vus "$EMPESRQUERY_VUS" \
   --argjson profileesraggquery_vus "$PROFILEESRAGGQUERY_VUS" \
   --argjson attendanceesrread_vus "$ATTENDANCEESRREAD_VUS" \
   --argjson employeejoinaggquery_vus "$EMPLOYEEJOINAGGQUERY_VUS" \
   --argjson empcomplexaggquery_vus "$EMPCOMPLEXAGGQUERY_VUS" \
   --argjson attendancecomplexaggquery_vus "$ATTENDANCECOMPLEXAGGQUERY_VUS" \
   --argjson employeeewrites_vus "$EMPLOYEEEWRITES_VUS" \
   --argjson employeeebulkwrite_vus "$EMPLOYEEEBULKWRITE_VUS" \
   --argjson employeeebulkupdate_vus "$EMPLOYEEEBULKUPDATE_VUS" \
   --argjson profilewrites_vus "$PROFILEWRITES_VUS" \
   '. + {run_id: $run_id, test_type: $test_type, vus: $vus, duration: $duration, batch_size: $batch_size, filename_profileesragg: $filename_profileesragg, filename_employeejoiagg: $filename_employeejoiagg, filename_empcomplexagg: $filename_empcomplexagg, filename_attendancecomplexagg: $filename_attendancecomplexagg, endpoint_name: $endpoint_name, weight_empreadtest: $weight_empreadtest, weight_profilereadtest: $weight_profilereadtest, weight_empesrquery: $weight_empesrquery, weight_profileesraggquery: $weight_profileesraggquery, weight_attendanceesrread: $weight_attendanceesrread, weight_employeejoinaggquery: $weight_employeejoinaggquery, weight_empcomplexaggquery: $weight_empcomplexaggquery, weight_attendancecomplexaggquery: $weight_attendancecomplexaggquery, weight_employeeewrites: $weight_employeeewrites, weight_employeeebulkwrite: $weight_employeeebulkwrite, weight_employeeebulkupdate: $weight_employeeebulkupdate, weight_profilewrites: $weight_profilewrites, empreadtest_vus: $empreadtest_vus, profilereadtest_vus: $profilereadtest_vus, empesrquery_vus: $empesrquery_vus, profileesraggquery_vus: $profileesraggquery_vus, attendanceesrread_vus: $attendanceesrread_vus, employeejoinaggquery_vus: $employeejoinaggquery_vus, empcomplexaggquery_vus: $empcomplexaggquery_vus, attendancecomplexaggquery_vus: $attendancecomplexaggquery_vus, employeeewrites_vus: $employeeewrites_vus, employeeebulkwrite_vus: $employeeebulkwrite_vus, employeeebulkupdate_vus: $employeeebulkupdate_vus, profilewrites_vus: $profilewrites_vus, db: "atlas"}' \
   "$SUMMARY_FILE" > "$TMP_FILE"

echo "📥 Importing summary into MongoDB hrms.k6_stats..."
mongoimport \
    --uri "$MONGO_URI" \
    --db hrms \
    --collection k6_stats \
    --file "$TMP_FILE"

rm -f "$TMP_FILE"

echo "✅ Weighted TestSet Mixed test complete."
echo "📊 VU Distribution Summary:"
echo "🔍 READ Operations:"
echo "   - Employee Reads:              ${EMPREADTEST_VUS}/${VUS} VUs (${WEIGHT_EMPREADTEST}%)"
echo "   - Profile Reads:               ${PROFILEREADTEST_VUS}/${VUS} VUs (${WEIGHT_PROFILEREADTEST}%)"
echo "   - Employee ESR Query:          ${EMPESRQUERY_VUS}/${VUS} VUs (${WEIGHT_EMPESRQUERY}%)"
echo "   - Profile ESR Aggregation:     ${PROFILEESRAGGQUERY_VUS}/${VUS} VUs (${WEIGHT_PROFILEESRAGGQUERY}%)"
echo "   - Attendance ESR Read:         ${ATTENDANCEESRREAD_VUS}/${VUS} VUs (${WEIGHT_ATTENDANCEESRREAD}%)"
echo "   - Employee Join Aggregation:   ${EMPLOYEEJOINAGGQUERY_VUS}/${VUS} VUs (${WEIGHT_EMPLOYEEJOINAGGQUERY}%)"
echo "   - Employee Complex Agg:        ${EMPCOMPLEXAGGQUERY_VUS}/${VUS} VUs (${WEIGHT_EMPCOMPLEXAGGQUERY}%)"
echo "   - Attendance Complex Agg:      ${ATTENDANCECOMPLEXAGGQUERY_VUS}/${VUS} VUs (${WEIGHT_ATTENDANCECOMPLEXAGGQUERY}%)"
echo "✍️  WRITE Operations:"
echo "   - Employee Writes:             ${EMPLOYEEEWRITES_VUS}/${VUS} VUs (${WEIGHT_EMPLOYEEEWRITES}%)"
echo "   - Employee Bulk Write:         ${EMPLOYEEEBULKWRITE_VUS}/${VUS} VUs (${WEIGHT_EMPLOYEEEBULKWRITE}%)"
echo "   - Employee Bulk Update:        ${EMPLOYEEEBULKUPDATE_VUS}/${VUS} VUs (${WEIGHT_EMPLOYEEEBULKUPDATE}%)"
echo "   - Profile Writes:              ${PROFILEWRITES_VUS}/${VUS} VUs (${WEIGHT_PROFILEWRITES}%)"
echo "📁 Results saved to: $RUN_DIR"
echo "🗄️  MongoDB collection: hrms.k6_stats (run_id: $RUN_ID)"
