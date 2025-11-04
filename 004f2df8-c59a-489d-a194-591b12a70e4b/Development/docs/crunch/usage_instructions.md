# Crunch.io Pipeline - Complete Usage Instructions

## 📋 Overview
This pipeline performs weekly Quality Control (QC) processing on streaming data from Crunch.io. It imports data, applies QC rules, creates dated flag columns, manages historical data incrementally, uploads results to Crunch, and joins QC flags back to the source dataset.

## 🚀 Quick Start

### Required Environment Variables
Set these environment variables before running:

```bash
# Crunch.io Authentication (REQUIRED)
export CRUNCH_EMAIL="your-email@example.com"
export CRUNCH_PASSWORD="your-password"

# Dataset Configuration (REQUIRED)
export CRUNCH_DATASET_NAME="streaming_dataset"  # Or use CRUNCH_DATASET_ID
export CRUNCH_DATASET_ID="abc123-dataset-id"    # Alternative to dataset name

# Upload Configuration (OPTIONAL)
export CRUNCH_FOLDER_NAME="QC_Uploads"  # Default folder for uploaded datasets
```

## 🔄 Weekly Execution Guide

### Week 1 (First Run)
1. Set environment variables with your Crunch credentials
2. Run all blocks from `crunch.authenticate` through `crunch.join_verification`
3. Pipeline will:
   - Import current week's data from Crunch
   - Apply QC rules and create `drop1keep0_YYYYMMDD` column
   - Initialize cumulative dataset (first run has no historical data)
   - Upload QC flags to Crunch with dataset name `QC_Flags_YYYYMMDD`
   - Join flag column back to streaming dataset

**Expected Output:**
- `historical_data_exists = False` (no previous week data)
- `cumulative_data` contains only current week's records
- New column `drop1keep0_20251020` appears in Crunch streaming dataset

### Week 2+ (Subsequent Runs)
1. Run the pipeline again 7 days later
2. Pipeline will:
   - Fetch previous week's data (with old `drop1keep0_YYYYMMDD` column)
   - Process new week's data with new QC flag column
   - Append new data to historical data (cumulative dataset grows weekly)
   - Upload cumulative dataset with ALL QC flag columns (current + historical)
   - Join NEW week's flag column to streaming dataset

**Expected Output:**
- `historical_data_exists = True` (found previous week's data)
- `cumulative_data` contains records from all weeks with multiple `drop1keep0_*` columns
- Streaming dataset gains a new `drop1keep0_20251027` column (previous columns remain)

## 📅 Date Column Naming Convention

**Format:** `drop1keep0_YYYYMMDD`

The date suffix changes with each weekly run, creating a new QC flag column:

| Week | Run Date | Column Name | Previous Column (7 days ago) |
|------|----------|-------------|------------------------------|
| 1 | Oct 20, 2025 | `drop1keep0_20251020` | None (first run) |
| 2 | Oct 27, 2025 | `drop1keep0_20251027` | `drop1keep0_20251020` |
| 3 | Nov 3, 2025 | `drop1keep0_20251103` | `drop1keep0_20251027` |

**Why dated columns?**
- Tracks QC decisions over time
- Allows comparison of record quality across weeks
- Enables historical analysis of data quality trends
- Cumulative dataset preserves all historical QC flags

## 🏗️ Pipeline Architecture

### Workflow Blocks

**1. Authentication & Import**
- `crunch.authenticate`: Authenticates with Crunch.io API
- `crunch.import_dataset`: Imports streaming dataset to pandas DataFrame

**2. QC Processing**
- `qc.mock_data_generator`: Generates test data (replace with real data import in production)
- `qc.apply_qc_logic`: Applies 5 QC rules and creates `drop1keep0_YYYYMMDD` flag column
- `qc.summary_report`: Generates QC statistics summary
- `qc.sample_flagged_records`: Samples records from keep/drop groups for review

**3. Incremental Data Management**
- `incremental.fetch_previous_week`: Fetches historical data from previous week (7 days ago)
- `incremental.append_new_rows`: Appends current week's data to historical data
- `incremental.summary`: Displays cumulative dataset statistics

**4. Upload to Crunch**
- `crunch.prepare_upload_data`: Selects `caseID` and `drop1keep0_YYYYMMDD` columns
- `crunch.create_folder_if_needed`: Creates target folder in Crunch if missing
- `crunch.upload_dataset_via_api`: Uploads QC dataset with name `QC_Flags_YYYYMMDD`

**5. Join Back to Source**
- `crunch.join_drop_column`: Uses Crunch Batch API to join flag column to streaming dataset
- `crunch.join_verification`: Verifies QC column was successfully added

## 📊 Data Flow

```
Crunch Streaming Dataset
         ↓
   Import to Pandas
         ↓
     Apply QC Rules
         ↓
 Create drop1keep0_YYYYMMDD column
         ↓
Fetch Previous Week's Data (drop1keep0_YYYYMMDD-7days)
         ↓
 Append to Cumulative Dataset
         ↓
Upload caseID + drop1keep0_YYYYMMDD to Crunch
         ↓
Join Flag Column Back to Streaming Dataset
         ↓
Streaming Dataset Now Has New QC Column
```

## ⚙️ Key Variables

- **`auth_token`** (str): Crunch.io API authentication token
- **`auth_success`** (bool): Whether authentication succeeded
- **`crunch_data`** (DataFrame): Imported streaming dataset
- **`qc_flagged_data`** (DataFrame): Data with QC flag column added
- **`flag_column_name`** (str): Dynamic column name (e.g., `drop1keep0_20251020`)
- **`date_suffix`** (str): Current date in YYYYMMDD format
- **`last_week_suffix`** (str): Date from 7 days ago in YYYYMMDD format
- **`previous_week_data`** (DataFrame): Historical data from previous run
- **`cumulative_data`** (DataFrame): Current + historical data combined
- **`crunch_upload_data`** (DataFrame): Upload dataset (caseID + flag column)
- **`join_success`** (bool): Whether join operation succeeded

## 🔍 Troubleshooting

### Authentication Fails
**Error:** `auth_success = False` or "401 Unauthorized"  
**Solution:**
- Check `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` are set correctly
- Remove extra spaces or quotes from environment variables
- Verify account has API access enabled

### Dataset Not Found
**Error:** Empty `crunch_data` DataFrame  
**Solution:**
- Verify `CRUNCH_DATASET_NAME` or `CRUNCH_DATASET_ID` is correct
- Check account has read permissions for the dataset
- Run `crunch.import_dataset` to see list of available datasets

### No Historical Data Every Week
**Symptom:** `historical_data_exists = False` on Week 2+  
**Solution:**
- Historical data persistence not implemented yet
- Update `incremental.fetch_previous_week` to read from database/storage
- Save `cumulative_data` to permanent storage after each run

### Upload Doesn't Work
**Symptom:** No error but dataset missing in Crunch  
**Solution:**
- Check block outputs for HTTP status codes
- Verify `CRUNCH_FOLDER_NAME` is correct
- Confirm account has write permissions

### Join Column Not Appearing
**Symptom:** QC flag column missing from streaming dataset  
**Solution:**
- Verify both datasets have matching `caseID` values
- Check join batch returned 201/202 status
- Wait 1-2 minutes for asynchronous processing
- Run `crunch.join_verification` to check variable catalog

### Wrong Date in Column Name
**Symptom:** Date suffix doesn't match today's date  
**Solution:**
- Date calculated using `datetime.now().strftime('%Y%m%d')`
- Check system clock is correct
- Ensure timezone is set properly

## ⚠️ Important Notes

- **Run weekly on the same day/time** for consistent date suffixes
- **First run creates initial dataset** - no historical data to append
- **Each week adds a new column** to streaming dataset (columns accumulate over time)
- **Cumulative dataset grows weekly** - contains all historical QC decisions
- **Credentials required for actual execution** - without credentials, blocks show planned logic only
- **caseID must be unique** - duplicate IDs will cause join issues
- **Batch operations are asynchronous** - allow processing time after API success

## 📚 See Also

- **crunch.upload_instructions**: Detailed upload process documentation
- **crunch.join_documentation**: Technical details on join implementation
- **crunch.qc_workflow_overview**: Complete workflow visualization and QC rules

## 💡 Tips

1. **Test with mock data first** - use `qc.mock_data_generator` before real data
2. **Check sample records** - review `qc.sample_flagged_records` output before uploading
3. **Monitor cumulative growth** - verify `new_rows_added` matches expected weekly volume
4. **Verify joins** - always run `crunch.join_verification` after upload
5. **Backup historical data** - save `cumulative_data` to external storage weekly