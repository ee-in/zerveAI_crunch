# 🏗️ Complete Pipeline Architecture Documentation

## Pipeline Overview

This pipeline implements a **weekly incremental QC workflow** for streaming data in Crunch.io. Each week, new data is imported, quality-checked, flagged, accumulated with historical data, uploaded to a Crunch.io folder, and joined back to the original streaming dataset.

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          WEEKLY EXECUTION CYCLE                         │
└─────────────────────────────────────────────────────────────────────────┘

    ┌─────────────────┐
    │  Environment    │
    │  Variables:     │
    │  - CRUNCH_EMAIL │
    │  - CRUNCH_PWD   │
    │  - DATASET_ID   │
    └────────┬────────┘
             │
             ↓
    ┌────────────────────────┐
    │  1. AUTHENTICATION      │
    │  crunch.authenticate    │
    │  ────────────────────   │
    │  ▸ POST /api/login/     │
    │  ▸ Obtain auth_token    │
    │  ▸ Set auth_success     │
    └────────┬───────────────┘
             │
             ↓
    ┌────────────────────────┐
    │  2. DATA IMPORT         │
    │  crunch.import_dataset  │
    │  ────────────────────   │
    │  ▸ GET /api/datasets/   │
    │  ▸ Find streaming DS    │
    │  ▸ Load → crunch_data   │
    └────────┬───────────────┘
             │
             ↓
    ┌────────────────────────┐
    │  3. MOCK/PREP DATA      │
    │  qc.mock_data_generator │
    │  ────────────────────   │
    │  ▸ Generate test data   │
    │  ▸ Add null values      │
    │  ▸ Create qc_input_data │
    └────────┬───────────────┘
             │
             ↓
    ┌────────────────────────────────────────────────┐
    │  4. QC LOGIC APPLICATION                        │
    │  qc.apply_qc_logic                             │
    │  ─────────────────────────────────────────     │
    │  Apply 5 QC rules:                             │
    │  ✓ Rule 1: Null session_duration → DROP        │
    │  ✓ Rule 2: Null data_quality_score → DROP      │
    │  ✓ Rule 3: has_error = True → DROP             │
    │  ✓ Rule 4: Response code 4xx/5xx → DROP        │
    │  ✓ Rule 5: data_quality_score < 0.6 → DROP     │
    │  ──────────────────────────────────────────    │
    │  ▸ Create drop1keep0_YYYYMMDD column           │
    │  ▸ Value = 0 (keep) or 1 (drop)                │
    │  ▸ Output: qc_flagged_data                     │
    └────────┬───────────────────────────────────────┘
             │
             ├──────────────────────┐
             │                      │
             ↓                      ↓
    ┌────────────────┐    ┌────────────────────┐
    │  5a. SUMMARY    │    │  5b. SAMPLES       │
    │  qc.summary     │    │  qc.sample_flagged │
    │  ─────────────  │    │  ───────────────── │
    │  ▸ Count keep/  │    │  ▸ Show 3 keep     │
    │    drop records │    │  ▸ Show 3 drop     │
    └────────┬────────┘    └────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  6. INCREMENTAL FETCH                        │
    │  incremental.fetch_previous_week             │
    │  ──────────────────────────────────────────  │
    │  ▸ Calculate date 7 days ago                 │
    │  ▸ Build column name: drop1keep0_YYYYMMDD    │
    │  ▸ Query historical data store               │
    │  ▸ Load previous_week_data (if exists)       │
    └────────┬────────────────────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  7. APPEND NEW ROWS                          │
    │  incremental.append_new_rows                 │
    │  ──────────────────────────────────────────  │
    │  IF historical data exists:                  │
    │    cumulative_data = concat(previous, new)   │
    │  ELSE:                                       │
    │    cumulative_data = new data (first run)    │
    │  ──────────────────────────────────────────  │
    │  ▸ Track new_rows_added                      │
    │  ▸ Preserve all historical flag columns      │
    └────────┬────────────────────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  8. PREPARE UPLOAD                           │
    │  crunch.prepare_upload_data                  │
    │  ──────────────────────────────────────────  │
    │  ▸ Select: record_id, drop1keep0_YYYYMMDD    │
    │  ▸ Rename record_id → caseID                 │
    │  ▸ Save to CSV: crunch_upload_data.csv       │
    │  ▸ Output: crunch_upload_data DataFrame      │
    └────────┬────────────────────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  9. CREATE FOLDER (if needed)                │
    │  crunch.create_folder_if_needed              │
    │  ──────────────────────────────────────────  │
    │  ▸ Check if "QC_Incremental_Flags" exists    │
    │  ▸ If not: POST /api/projects/               │
    │  ▸ Store folder_url                          │
    └────────┬────────────────────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  10. UPLOAD TO CRUNCH FOLDER                 │
    │  crunch.upload_dataset_via_api               │
    │  ──────────────────────────────────────────  │
    │  ▸ Build dataset name: QC_Flags_YYYYMMDD     │
    │  ▸ Convert DataFrame to Crunch Shoji format  │
    │  ▸ POST /api/datasets/ with payload          │
    │  ▸ Move dataset to target folder             │
    │  ▸ Store dataset_upload_url                  │
    └────────┬────────────────────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  11. JOIN BACK TO STREAMING DATASET          │
    │  crunch.join_drop_column                     │
    │  ──────────────────────────────────────────  │
    │  ▸ Match on caseID (common key)              │
    │  ▸ Create batch join operation               │
    │  ▸ Add drop1keep0_YYYYMMDD to streaming DS   │
    │  ▸ Verify join success                       │
    └────────┬────────────────────────────────────┘
             │
             ↓
    ┌─────────────────────────────────────────────┐
    │  12. VERIFICATION                            │
    │  crunch.join_verification                    │
    │  ──────────────────────────────────────────  │
    │  ▸ Confirm column added to streaming dataset │
    │  ▸ Validate record counts                    │
    │  ▸ Display sample records                    │
    └─────────────────────────────────────────────┘

```

---

## 🔑 Key Variables & Their Purpose

### Authentication Variables
- **`crunch_email`**: Email for Crunch.io API authentication
- **`crunch_password`**: Password for Crunch.io API authentication
- **`api_base_url`**: Base URL for Crunch.io API (`https://app.crunch.io/api/`)
- **`auth_token`**: Session token obtained after successful authentication
- **`auth_success`**: Boolean flag indicating authentication status

### Dataset Identifiers
- **`dataset_id`**: Unique identifier for the streaming dataset in Crunch.io
- **`dataset_name`**: Human-readable name of the streaming dataset
- **`crunch_data`**: DataFrame containing imported streaming dataset records

### QC Data Variables
- **`qc_input_data`**: Input DataFrame for QC processing (100 rows × 8 columns)
  - Columns: record_id, timestamp, user_id, session_duration, page_views, has_error, response_code, data_quality_score
- **`qc_flagged_data`**: Output DataFrame with QC flag column added (100 rows × 9 columns)
- **`drop_flag`**: Series of 0s (keep) and 1s (drop) based on QC rules

### Date & Column Naming
- **`date_suffix`**: Current date in YYYYMMDD format (e.g., "20251020")
- **`flag_column_name`**: Dynamically generated column name (e.g., "drop1keep0_20251020")
- **`last_week_suffix`**: Date suffix from 7 days ago (e.g., "20251013")
- **`last_week_column`**: Previous week's flag column name

### Incremental Processing
- **`previous_week_data`**: DataFrame with last week's cumulative data (empty on first run)
- **`cumulative_data`**: Combined historical + new data with all flag columns
- **`new_rows_added`**: Count of records added in current execution
- **`historical_data_exists`**: Boolean indicating if prior week data was found

### Upload Variables
- **`crunch_upload_data`**: Prepared DataFrame for upload (caseID + drop1keep0_YYYYMMDD)
- **`csv_path`**: File path to CSV export (`/tmp/crunch_upload_data.csv`)
- **`upload_dataset_name`**: Name for uploaded dataset (e.g., "QC_Flags_20251020")
- **`target_folder_name`**: Folder name in Crunch.io ("QC_Incremental_Flags")
- **`folder_url`**: API URL of the Crunch.io folder
- **`dataset_upload_url`**: API URL of the uploaded dataset

### Join Variables
- **`join_success`**: Boolean indicating if join operation succeeded
- **`join_details`**: Dictionary with join metadata (method, URLs, keys)

---

## 🔍 QC Rules Explained

The pipeline applies **5 quality control rules** to determine which records to keep (0) or drop (1):

| Rule | Condition | Action | Variable |
|------|-----------|--------|----------|
| 1 | `session_duration IS NULL` | DROP (1) | `has_null_session` |
| 2 | `data_quality_score IS NULL` | DROP (1) | `has_null_quality` |
| 3 | `has_error = True` | DROP (1) | `has_errors` |
| 4 | `response_code IN (404, 500, 503)` | DROP (1) | `has_error_code` |
| 5 | `data_quality_score < 0.6` | DROP (1) | `low_quality_score` |

**Combined Logic**: `drop_flag = (Rule 1 OR Rule 2 OR Rule 3 OR Rule 4 OR Rule 5)`

If **any** rule is triggered, the record is flagged with `1` (drop). Otherwise, it's flagged with `0` (keep).

---

## ⚙️ Incremental Update Mechanism

### How It Works:
1. **Week 1** (First Run):
   - No historical data exists
   - Process 100 new records
   - Create `drop1keep0_20251020` column
   - Upload dataset with 100 rows

2. **Week 2** (Subsequent Run):
   - Fetch previous week's data (100 rows with `drop1keep0_20251020`)
   - Process 100 new records
   - Create `drop1keep0_20251027` column for new data
   - **Append**: Concatenate old + new → 200 rows total
   - Both columns preserved: `drop1keep0_20251020` and `drop1keep0_20251027`
   - Upload dataset with 200 rows

3. **Week 3**:
   - Fetch previous cumulative data (200 rows)
   - Process 100 new records
   - Create `drop1keep0_20251103` column
   - Append → 300 rows total
   - All three flag columns retained

### Why This Matters:
- **Historical tracking**: See how QC decisions change over time
- **Audit trail**: Know exactly when each record was flagged
- **Reprocessing**: Re-run QC on old records with updated rules
- **Compliance**: Maintain full data lineage

---

## 📤 Crunch.io Folder Upload Process

### Step 1: Folder Creation
- **Target Folder**: `QC_Incremental_Flags`
- **API Endpoint**: `POST /api/projects/`
- **Check**: If folder exists, reuse; if not, create new

### Step 2: Dataset Preparation
- **Format**: Crunch Shoji format (JSON)
- **Columns**: 
  - `caseID` (numeric, record identifier)
  - `drop1keep0_YYYYMMDD` (numeric, 0 or 1)
- **Metadata**: Type definitions and aliases

### Step 3: Dataset Upload
- **Name**: `QC_Flags_YYYYMMDD`
- **API Endpoint**: `POST /api/datasets/`
- **Payload Structure**:
```json
{
  "element": "shoji:entity",
  "body": {
    "name": "QC_Flags_20251020",
    "description": "QC flagged records with caseID and drop1keep0_20251020",
    "table": {
      "metadata": {...},
      "data": {...}
    }
  }
}
```

### Step 4: Move to Folder
- **API Endpoint**: `PATCH /api/datasets/{id}/`
- **Payload**: `{"project": "<folder_url>"}`

---

## 🔗 Join Back to Streaming Dataset

### Join Strategy: **Batch-based Variable Addition**

**Goal**: Add the `drop1keep0_YYYYMMDD` column from the uploaded dataset to the original streaming dataset.

### Implementation:
1. **Source**: Uploaded dataset (`QC_Flags_20251020`)
2. **Target**: Streaming dataset (original data)
3. **Join Key**: `caseID` (must exist in both datasets)
4. **Method**: Crunch.io Batches API

### API Call:
```http
POST /api/datasets/{target_id}/batches/
{
  "element": "shoji:entity",
  "body": {
    "source": "<uploaded_dataset_url>",
    "autorollback": true,
    "where": {
      "function": "==",
      "args": [
        {"variable": "caseID"},
        {"variable": "caseID"}
      ]
    }
  }
}
```

### Result:
- New column `drop1keep0_20251020` appears in streaming dataset
- Each record's flag is matched by `caseID`
- Streaming dataset now has QC flag for filtering/analysis

---

## 🎯 Success Criteria

✅ **Complete when**:
1. All blocks execute successfully
2. Data flows from authentication → import → QC → incremental → upload → join
3. Each week's run appends new data to historical cumulative dataset
4. Flag column is uploaded to Crunch.io folder
5. Flag column is joined back to streaming dataset by caseID

---

## 📋 Troubleshooting Guide

### Authentication Failures
- **Symptom**: `auth_success = False`
- **Solution**: Set environment variables `CRUNCH_EMAIL` and `CRUNCH_PASSWORD`
- **Note**: Pipeline continues with mock data when auth fails

### Missing Dataset ID
- **Symptom**: `dataset_id` is empty
- **Solution**: Set `CRUNCH_DATASET_ID` environment variable or search by name

### Join Failures
- **Symptom**: `join_success = False`
- **Cause**: Missing `caseID` column or mismatched identifiers
- **Solution**: Ensure both datasets have matching `caseID` values

### First Run vs. Subsequent Runs
- **First Run**: `historical_data_exists = False` → Initialize cumulative data
- **Later Runs**: Fetch previous data, append new rows, preserve all flag columns

---

## 🔄 Pipeline Execution Frequency

**Recommended Schedule**: **Weekly** (every 7 days)

- Aligns with date suffix calculation (`last_week_date = now - 7 days`)
- Ensures one flag column per week
- Maintains clean naming convention (`drop1keep0_YYYYMMDD`)

---

## 📦 Output Artifacts

| Artifact | Location | Description |
|----------|----------|-------------|
| CSV File | `/tmp/crunch_upload_data.csv` | Local export for debugging |
| Crunch Dataset | `QC_Incremental_Flags/QC_Flags_YYYYMMDD` | Uploaded dataset in folder |
| Streaming Dataset Column | Original dataset → new variable | Joined flag column |
| Canvas Variables | All downstream blocks | Python objects for analysis |

---

## 🚀 Next Steps for Production

1. **Configure Environment Variables**:
   - `CRUNCH_EMAIL`, `CRUNCH_PASSWORD`
   - `CRUNCH_DATASET_ID` or `CRUNCH_DATASET_NAME`

2. **Replace Mock Data**:
   - Modify `qc.mock_data_generator` to use real data source

3. **Persist Historical Data**:
   - Store cumulative data in database or S3
   - Update `incremental.fetch_previous_week` to query storage

4. **Schedule Execution**:
   - Use Zerve scheduled jobs or external scheduler (Airflow, cron)
   - Run weekly on same day/time

5. **Add Error Notifications**:
   - Email alerts on authentication failures
   - Slack notifications on join failures

6. **Monitor Execution**:
   - Track `new_rows_added` over time
   - Alert if no new data detected

---

*This documentation provides a complete technical reference for the incremental QC pipeline. All components, variables, and data flows are mapped for end-to-end understanding.*