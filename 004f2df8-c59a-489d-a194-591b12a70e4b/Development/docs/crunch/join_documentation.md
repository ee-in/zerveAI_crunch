# Crunch.io Dataset Join Operations - Complete Documentation

## 📋 Overview
This section joins the QC flag column (`drop1keep0_YYYYMMDD`) from the uploaded dataset back to the original Crunch.io streaming dataset. The join uses `caseID` as the matching key, appending the QC flag as a new variable to the source dataset.

## 🎯 Purpose
- Add QC flag column to the streaming dataset for filtering and analysis
- Enable users to filter records by QC status directly in Crunch
- Preserve join history by adding new dated columns each week
- Match records accurately using unique `caseID` identifier

## 🔗 Join Implementation

### Method: Crunch.io Batch API
The implementation uses Crunch's **Batches endpoint** to append variables from the uploaded QC dataset to the target streaming dataset.

**API Endpoint:**
```
POST {api_base_url}datasets/{target_dataset_id}/batches/
```

**Why Batch API?**
- Designed specifically for appending variables from one dataset to another
- Handles matching by shared identifier automatically
- Supports conditional joins with `where` clauses
- Provides transaction safety with `autorollback` option
- Asynchronous processing for large datasets

### Join Process Steps

#### Step 1: Fetch Target Dataset (`crunch.join_drop_column`)
Retrieves streaming dataset metadata to get dataset URL and verify access.

```python
GET {api_base_url}datasets/{dataset_id}/
```

#### Step 2: Create Join Batch
Posts batch request with source dataset URL and join condition.

**Batch Payload:**
```json
{
  "element": "shoji:entity",
  "body": {
    "source": "{upload_dataset_url}",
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

**Payload Components:**
- **`source`**: URL of the uploaded QC dataset (from `crunch.upload_dataset_via_api`)
- **`autorollback`**: If true, batch rolls back on failure (maintains data integrity)
- **`where`**: Join condition matching `caseID` in both datasets

#### Step 3: Process Join (Automatic)
Crunch processes the batch asynchronously:
1. Matches records by `caseID` in source and target datasets
2. Appends `drop1keep0_YYYYMMDD` column to matched records in target
3. Unmatched records in target remain unchanged (no flag added)
4. Returns batch status URL for monitoring

#### Step 4: Verify Join (`crunch.join_verification`)
Checks that the QC flag column was successfully added to the streaming dataset.

```python
GET {api_base_url}datasets/{dataset_id}/variables/
```

Searches variable catalog for `drop1keep0_YYYYMMDD` column.

## 🔑 Join Key: caseID

**Why caseID?**
- Unique identifier for each record
- Present in both source (streaming) and uploaded (QC) datasets
- Renamed from `record_id` during upload preparation
- Ensures accurate 1-to-1 matching

**caseID Requirements:**
- ✅ Must be unique in both datasets
- ✅ Must be integer type
- ✅ No null values allowed
- ✅ Exact match required (case-sensitive if string)

**What happens to unmatched records?**
- Records in target dataset without matching `caseID` in source → no flag added
- Records in source dataset without matching `caseID` in target → ignored

## 📅 Weekly Join Behavior

### Week 1 (First Run)
**Before Join:**
- Streaming dataset columns: `record_id, timestamp, user_id, ...`

**After Join:**
- Streaming dataset columns: `record_id, timestamp, user_id, ..., drop1keep0_20251020`

**Result:**
- 1 new QC flag column added

### Week 2
**Before Join:**
- Streaming dataset columns: `record_id, timestamp, user_id, ..., drop1keep0_20251020`

**After Join:**
- Streaming dataset columns: `record_id, timestamp, user_id, ..., drop1keep0_20251020, drop1keep0_20251027`

**Result:**
- 2nd QC flag column added (first column remains)

### Week 3
**Before Join:**
- Streaming dataset columns: `record_id, timestamp, user_id, ..., drop1keep0_20251020, drop1keep0_20251027`

**After Join:**
- Streaming dataset columns: `record_id, timestamp, user_id, ..., drop1keep0_20251020, drop1keep0_20251027, drop1keep0_20251103`

**Result:**
- 3rd QC flag column added (previous columns remain)

**Pattern:** Each week adds a new dated QC flag column. Historical columns are never modified or removed.

## 📊 Join Status Variables

After running `crunch.join_drop_column`, check these variables:

- **`join_success`** (bool): Whether batch creation succeeded
- **`join_details`** (dict): Detailed join information

**join_details Structure:**
```python
{
  "method": "batch_join",
  "batch_url": "https://app.crunch.io/api/datasets/.../batches/...",
  "source_dataset": "QC_Flags_20251020",
  "target_dataset": "streaming_dataset",
  "join_key": "caseID",
  "column_added": "drop1keep0_20251020"
}
```

**Successful Join:**
```python
join_success = True
join_details = {
  "method": "batch_join",
  "batch_url": "https://app.crunch.io/api/datasets/abc123/batches/def456",
  "source_dataset": "QC_Flags_20251020",
  "target_dataset": "streaming_dataset",
  "join_key": "caseID",
  "column_added": "drop1keep0_20251020"
}
```

**Failed Join (No Credentials):**
```python
join_success = False
join_details = None
```

## 🔄 Alternative Join Approaches

Crunch.io supports multiple methods for joining/appending data. Here's why we chose Batch API:

### 1. Batch API (Current Implementation) ✅
**Pros:**
- Purpose-built for appending variables
- Handles matching automatically
- Transactional with rollback support
- Works with large datasets
- Asynchronous processing

**Cons:**
- Requires waiting for async processing
- More complex API structure

**Use Case:** Best for appending new variables from one dataset to another

### 2. Derived Variables
**Pros:**
- Creates calculated fields
- No data duplication
- Real-time computation

**Cons:**
- Slower for complex joins
- Limited to expression-based logic
- Not suitable for uploading external data

**Use Case:** Best for calculated fields based on existing variables

### 3. Transform API
**Pros:**
- Powerful data manipulation
- Supports complex transformations

**Cons:**
- More complex setup
- Overkill for simple joins

**Use Case:** Best for major dataset restructuring

### 4. Manual CSV Import with Matching IDs
**Pros:**
- Simple UI-based process
- No API coding required

**Cons:**
- Not automatable
- Requires manual steps weekly
- Error-prone

**Use Case:** Best for one-time imports

**Conclusion:** Batch API is optimal for this pipeline's weekly automated joins.

## 🔍 Troubleshooting

### Issue: join_success = False Every Time
**Cause:** Missing authentication or invalid credentials  
**Solution:**
- Verify `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` are set
- Run `crunch.authenticate` first to check `auth_success = True`
- Check account has write permissions on target dataset

### Issue: Join Succeeds But Column Not Visible
**Cause:** Asynchronous processing not yet complete  
**Solution:**
- Wait 1-2 minutes after batch creation
- Run `crunch.join_verification` block to check variable catalog
- Check batch status by visiting `batch_url` in join_details
- Refresh Crunch.io web interface (may cache old schema)

### Issue: "Variable Already Exists" Error
**Cause:** Column with same name already exists in dataset  
**Solution:**
- This is expected on duplicate runs with same date!
- Check if column was added in previous run
- Skip join if column already exists
- Only join if running with new week's data (new date suffix)

### Issue: Some Records Don't Have QC Flag
**Cause:** caseID mismatch between source and target  
**Solution:**
- Verify `caseID` exists in both datasets
- Check for null caseID values: `df['caseID'].isna().sum()`
- Verify caseID data types match (both integer or both string)
- Check for duplicate caseIDs: `df['caseID'].duplicated().sum()`
- Confirm record exists in BOTH datasets (join only matches existing IDs)

### Issue: Join Batch Returns 400 Bad Request
**Cause:** Invalid batch payload structure  
**Solution:**
- Verify `upload_dataset_url` is valid and not `None`
- Check target dataset ID is correct
- Ensure `where` clause has correct syntax
- Verify both datasets have `caseID` variable

### Issue: Join Batch Returns 403 Forbidden
**Cause:** Insufficient permissions on target dataset  
**Solution:**
- Contact dataset owner for write access
- Verify account is editor or owner (not just viewer)
- Check organization-level permissions

### Issue: Wrong Column Name Joined
**Cause:** Date suffix mismatch between upload and join  
**Solution:**
- Both upload and join use same `flag_column_name` variable
- Variable flows through pipeline: `qc.apply_qc_logic` → `crunch.prepare_upload_data` → `crunch.join_drop_column`
- Verify connections between blocks are intact
- Check `flag_column_name` value: should be `drop1keep0_YYYYMMDD`

### Issue: Multiple QC Columns with Same Date
**Cause:** Join ran multiple times on same date  
**Solution:**
- Crunch prevents duplicate variable names (should error, not duplicate)
- If duplicates exist, manually delete extra columns in Crunch UI
- Add check in pipeline to skip join if column already exists

### Issue: Batch Processing Stuck/Timeout
**Cause:** Very large dataset causing slow processing  
**Solution:**
- Check batch status URL for progress
- Batches can take 10+ minutes for millions of rows
- Wait up to 30 minutes for large datasets
- If truly stuck, contact Crunch support with batch URL

## 📋 Pre-Join Checklist

Before running join blocks, verify:

✅ Upload completed successfully (`upload_success_status = True`)  
✅ `dataset_upload_url` is not `None`  
✅ Target dataset ID is correct  
✅ Both datasets have `caseID` column  
✅ Authentication succeeded (`auth_success = True`)  
✅ Account has write permissions on target dataset  
✅ QC flag column does NOT already exist (avoid duplicate joins)

## 📚 API Reference

### Create Batch Join
```bash
POST https://app.crunch.io/api/datasets/{target_dataset_id}/batches/
Content-Type: application/json
Authorization: Bearer {auth_token}

{
  "element": "shoji:entity",
  "body": {
    "source": "https://app.crunch.io/api/datasets/{source_dataset_id}/",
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

**Response (201 Created):**
```json
{
  "element": "shoji:view",
  "value": "https://app.crunch.io/api/datasets/.../batches/..."
}
```

### Check Batch Status
```bash
GET https://app.crunch.io/api/datasets/{dataset_id}/batches/{batch_id}/
Authorization: Bearer {auth_token}
```

**Response:**
```json
{
  "element": "shoji:entity",
  "body": {
    "status": "completed",  // or "processing", "failed"
    "id": "batch_id"
  }
}
```

### Verify Variable Added
```bash
GET https://app.crunch.io/api/datasets/{dataset_id}/variables/
Authorization: Bearer {auth_token}
```

Search response for variable with name `drop1keep0_YYYYMMDD`.

## 🕐 Join Processing Time

Expected processing times based on dataset size:

| Dataset Size | Typical Processing Time |
|--------------|------------------------|
| < 10,000 rows | 10-30 seconds |
| 10,000 - 100,000 rows | 30 seconds - 2 minutes |
| 100,000 - 1M rows | 2-10 minutes |
| 1M+ rows | 10-30+ minutes |

**Note:** Times vary based on Crunch server load and network conditions.

## ⚠️ Important Notes

- **Joins are asynchronous** - API returns immediately but processing continues in background
- **Check batch status** - use batch URL to monitor progress
- **Autorollback ensures safety** - failed joins don't corrupt data
- **Matched records only** - unmatched records in target stay unchanged
- **caseID must be unique** - duplicate IDs cause unpredictable matching
- **Column names are permanent** - can't rename after join (delete and rejoin if needed)
- **Each week adds new column** - historical columns remain unchanged
- **Weekly joins accumulate** - streaming dataset grows one column per week
- **Skip duplicate joins** - check if column exists before joining
- **Credentials required** - without auth token, join planning shown but not executed

## 💡 Best Practices

1. **Verify caseID uniqueness** - check for duplicates before upload
2. **Monitor batch processing** - don't assume immediate completion
3. **Check variable catalog after join** - confirm column added successfully
4. **Run join verification** - always execute `crunch.join_verification` block
5. **Wait between upload and join** - allow 30 seconds for upload to finalize
6. **Avoid duplicate joins** - check if column exists (prevents errors and confusion)
7. **Document join history** - track which weeks were joined successfully
8. **Test with small dataset first** - validate join logic before production

## 🔗 Related Blocks

- **crunch.upload_dataset_via_api**: Creates source dataset for join (must run first)
- **crunch.join_verification**: Verifies join succeeded by checking variable catalog
- **crunch.prepare_upload_data**: Prepares caseID column used as join key
- **qc.apply_qc_logic**: Creates the QC flag column that gets joined