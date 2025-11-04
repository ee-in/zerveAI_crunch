# QC Workflow Overview

## 📊 Purpose
This pipeline processes streaming data from Crunch.io, applies quality control (QC) rules, and uploads flagged records back to Crunch for analysis and filtering.

## 🔄 Weekly Execution Process

### Step 1: Data Import
**Block:** `crunch.authenticate` → `crunch.import_dataset`
- Authenticates with Crunch.io API
- Imports streaming dataset into pandas DataFrame
- Output: `crunch_data` DataFrame

### Step 2: QC Processing
**Blocks:** `qc.mock_data_generator` → `qc.apply_qc_logic`

**QC Rules Applied:**
1. **Null session_duration**: Drop records with missing session duration
2. **Null data_quality_score**: Drop records with missing quality scores
3. **Has errors**: Drop records where `has_error = True`
4. **Error response codes**: Drop records with 4xx/5xx HTTP codes (404, 500, 503)
5. **Low quality score**: Drop records with `data_quality_score < 0.6`

**Flag Column Creation:**
- Column name: `drop1keep0_YYYYMMDD` (date suffix changes each run)
- Values: `0` = keep record, `1` = drop record
- Example: `drop1keep0_20251020` for October 20, 2025

**Output:** `qc_flagged_data` DataFrame with added QC flag column

### Step 3: QC Summary & Sampling
**Blocks:** `qc.summary_report`, `qc.sample_flagged_records`
- Generates summary statistics (records to keep vs. drop)
- Samples 3 records from each category for manual review

### Step 4: Incremental Data Management
**Blocks:** `incremental.fetch_previous_week` → `incremental.append_new_rows` → `incremental.summary`

**Date Column Naming Convention:**
- Current week: `drop1keep0_YYYYMMDD` (e.g., `drop1keep0_20251020`)
- Previous week: `drop1keep0_YYYYMMDD` (calculated as 7 days ago, e.g., `drop1keep0_20251013`)

**Process:**
1. Calculate last week's date suffix (current date - 7 days)
2. Attempt to fetch historical data with previous week's column
3. Append current week's data to historical data
4. Create cumulative dataset with both old and new QC flags

**First Run Behavior:**
- If no historical data exists, initialize cumulative dataset with current week's data only
- Variable `historical_data_exists = False` indicates first run

### Step 5: Upload Preparation
**Block:** `crunch.prepare_upload_data`
- Selects only `caseID` and `drop1keep0_YYYYMMDD` columns
- Renames `record_id` to `caseID` for Crunch compatibility
- Output: `crunch_upload_data` DataFrame (2 columns)

### Step 6: Upload to Crunch
**Blocks:** `crunch.create_folder_if_needed` → `crunch.upload_dataset_via_api`
- Creates folder if it doesn't exist (default: "QC_Uploads")
- Uploads dataset named `QC_Flags_YYYYMMDD`
- Moves uploaded dataset to target folder

### Step 7: Join QC Flags Back to Source
**Blocks:** `crunch.join_drop_column` → `crunch.join_verification`
- Uses Crunch.io Batch API to join QC flag column to original dataset
- Matches records by `caseID`
- Appends `drop1keep0_YYYYMMDD` column to streaming dataset
- Verifies join success by checking variable catalog

## 📅 Date Suffix Examples

| Run Date | Date Suffix | Current Week Column | Previous Week Column (7 days ago) |
|----------|-------------|---------------------|-----------------------------------|
| Oct 20, 2025 | 20251020 | drop1keep0_20251020 | drop1keep0_20251013 |
| Oct 27, 2025 | 20251027 | drop1keep0_20251027 | drop1keep0_20251020 |
| Nov 3, 2025 | 20251103 | drop1keep0_20251103 | drop1keep0_20251027 |

## 🔍 Troubleshooting Tips

### Issue: Authentication Failures
**Symptoms:** `auth_success = False` or "Invalid credentials" errors  
**Solution:** 
- Verify `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` environment variables are set correctly
- Check for typos or extra spaces in credentials
- Confirm account has access to the target dataset

### Issue: Dataset Not Found
**Symptoms:** Empty `crunch_data` DataFrame or "Dataset not found" messages  
**Solution:**
- Verify `CRUNCH_DATASET_ID` or `CRUNCH_DATASET_NAME` is correct
- Check user has permission to access the dataset
- List available datasets using the API to confirm name/ID

### Issue: Missing Historical Data
**Symptoms:** `historical_data_exists = False` every week  
**Solution:**
- Implement persistent storage (database, S3, or file system)
- Save `cumulative_data` after each run to a queryable location
- Update `incremental.fetch_previous_week` to read from storage

### Issue: Variable Conflict Errors
**Symptoms:** "Variable X is defined in multiple places"  
**Solution:**
- Ensure each block uses unique variable names
- Use `_` prefix for temporary variables (e.g., `_temp_df`)
- Avoid reusing variable names across parallel branches

### Issue: Upload Fails Silently
**Symptoms:** No error but dataset doesn't appear in Crunch  
**Solution:**
- Check upload response status codes in block output
- Verify folder name matches expected location
- Confirm user has write permissions to target folder

### Issue: Join Not Working
**Symptoms:** QC flag column not appearing in streaming dataset  
**Solution:**
- Verify both datasets have matching `caseID` column
- Check batch creation returned 201/202 status code
- Allow time for asynchronous join processing to complete
- Use `crunch.join_verification` to confirm variable was added

### Issue: Wrong Date Suffix
**Symptoms:** Date suffix doesn't match expected format  
**Solution:**
- Date suffix uses format `YYYYMMDD` (e.g., 20251020)
- Calculated using `datetime.now().strftime('%Y%m%d')`
- Previous week calculated as `datetime.now() - timedelta(days=7)`
- Ensure system clock is correct

## ⚠️ Important Notes

- **Date column names change weekly** - scripts must dynamically construct column names using date suffix
- **First run has no historical data** - workflow handles this gracefully by initializing cumulative dataset
- **Credentials required for upload** - without valid credentials, blocks show planned logic but don't execute
- **Batch operations are asynchronous** - join may take time to complete after API returns success
- **caseID is the join key** - must be unique and present in both datasets for successful join