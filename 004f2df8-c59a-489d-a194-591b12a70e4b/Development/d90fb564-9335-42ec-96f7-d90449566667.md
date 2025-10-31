# pipeline_config.example.yml - Configuration Reference

Complete configuration file showing all customizable parameters for the Crunch.io QC Pipeline.

**Copy to `config/pipeline_config.yml` and customize for your use case.**

---

## Full Configuration

```yaml
# =============================================================================
# Crunch.io QC Pipeline Configuration
# =============================================================================

# Pipeline metadata
pipeline:
  name: "Crunch.io QC Pipeline"
  version: "1.0.0"
  description: "Weekly automated QC for streaming datasets"

# =============================================================================
# STAGE 1: DATA IMPORT
# =============================================================================
import:
  # Dataset identification (use EITHER id OR name)
  dataset:
    id: "abc123-def456-ghi789-jkl012"      # Dataset UUID (recommended)
    # name: "streaming_dataset_name"        # Or dataset name (alternative)
  
  # API configuration
  api:
    base_url: "https://app.crunch.io/api/"
    timeout_seconds: 300
    retry_attempts: 3

# =============================================================================
# STAGE 2: QC LOGIC
# =============================================================================
qc:
  # Flag column naming
  flag_column:
    prefix: "drop1keep0_"
    date_format: "%Y%m%d"                   # Result: drop1keep0_20250122
  
  # QC Rules - Customize for your data quality requirements
  rules:
    # Rule 1: Null session duration
    - name: "null_session_duration"
      description: "Drop records with null session_duration"
      enabled: true
      action: "DROP"                        # 1 in flag column
    
    # Rule 2: Null quality score
    - name: "null_quality_score"
      description: "Drop records with null data_quality_score"
      enabled: true
      action: "DROP"
    
    # Rule 3: Has errors
    - name: "has_errors"
      description: "Drop records with has_error = TRUE"
      enabled: true
      action: "DROP"
    
    # Rule 4: Error response codes
    - name: "error_response_codes"
      description: "Drop records with HTTP error codes"
      enabled: true
      action: "DROP"
      parameters:
        error_codes: [404, 500, 503]
    
    # Rule 5: Low quality score threshold
    - name: "low_quality_threshold"
      description: "Drop records below quality threshold"
      enabled: true
      action: "DROP"
      parameters:
        threshold: 0.6                      # ⚙️ CUSTOMIZE THIS VALUE
  
  # Default action for records passing all rules
  default_action: "KEEP"                    # 0 in flag column

# =============================================================================
# STAGE 3: INCREMENTAL UPDATE
# =============================================================================
incremental:
  # How far back to look for previous data
  lookback:
    weeks: 1                                # Look back 1 week
    reference_date: "current"               # or "last_run"
  
  # Where to find historical data
  storage:
    type: "crunch"                          # Currently only Crunch.io supported
    folder_name: "QC_Historical_Data"
  
  # Duplicate handling
  duplicates:
    check: true
    action: "keep_last"                     # Options: keep_first, keep_last, remove_all

# =============================================================================
# STAGE 4: UPLOAD
# =============================================================================
upload:
  # Upload dataset naming
  dataset_name:
    prefix: "QC_Flags_"
    date_format: "%Y%m%d"                   # Result: QC_Flags_20250122
  
  # Target folder in Crunch.io
  folder:
    name: "QC_Incremental_Flags"            # ⚙️ CUSTOMIZE FOLDER NAME
    create_if_missing: true
    path: "/"                               # Root folder or nested: /Projects/QC/
  
  # Columns to include in upload
  columns:
    - "caseID"                              # Required for join
    - "drop1keep0_YYYYMMDD"                 # Flag column (actual date used)
  
  # Upload options
  options:
    replace_if_exists: false
    is_private: true

# =============================================================================
# STAGE 5: JOIN
# =============================================================================
join:
  # Source dataset (uploaded QC flags)
  source:
    use_uploaded: true                      # Use dataset from Stage 4
  
  # Target dataset (streaming dataset)
  target:
    use_import_dataset: true                # Use dataset from Stage 1
  
  # Join key mapping
  keys:
    source_key: "caseID"
    target_key: "record_id"                 # Or "caseID" if same name
  
  # Join configuration
  type: "left"                              # Options: left, inner, outer
  
  # Columns to copy from source to target
  columns:
    - "drop1keep0_YYYYMMDD"
  
  # Behavior options
  behavior:
    update_existing: true                   # Update if flag column exists
    add_new_records: false                  # Don't add new caseIDs
```

---

## 🔧 Customization Examples

### Example 1: Change QC Threshold
```yaml
qc:
  rules:
    - name: "low_quality_threshold"
      parameters:
        threshold: 0.7                      # Changed from 0.6 to 0.7
```

### Example 2: Add New QC Rule
```yaml
qc:
  rules:
    - name: "short_session_duration"
      description: "Drop sessions < 30 seconds"
      enabled: true
      action: "DROP"
      parameters:
        min_duration: 30
```

### Example 3: Change Upload Folder
```yaml
upload:
  folder:
    name: "Production_QC_Flags"
    path: "/Projects/Production/"
```

### Example 4: Different Dataset
```yaml
import:
  dataset:
    id: "xyz789-abc123-def456-ghi789"      # New dataset UUID
```

---

## 📝 Usage in R Scripts

```r
# Load configuration
library(yaml)
config <- read_yaml("config/pipeline_config.yml")

# Access values
dataset_id <- config$import$dataset$id
qc_threshold <- config$qc$rules[[5]]$parameters$threshold
folder_name <- config$upload$folder$name
```

---

## 🔄 Environment Variable Override

GitLab CI/CD variables take precedence over config file:

```r
# Environment variable overrides config file
dataset_id <- Sys.getenv("CRUNCH_DATASET_ID", 
                         unset = config$import$dataset$id)
```

---

## ⚙️ Key Customizable Parameters

**Dataset IDs** (`import.dataset.id`) - Which dataset to process

**QC Threshold** (`qc.rules[4].parameters.threshold`) - Quality score minimum (default: 0.6)

**Folder Paths** (`upload.folder.name`) - Where to store QC flag datasets

**QC Logic** (`qc.rules`) - Add/remove/modify quality control rules

**Lookback Period** (`incremental.lookback.weeks`) - How far back to fetch historical data

---

## 📌 Notes

- Environment variables override config values in production
- GitLab CI/CD uses: `CRUNCH_DATASET_ID`, `CRUNCH_FOLDER_NAME`, etc.
- Config file is useful for local testing and documentation
- Never commit credentials to this file - use `.env` or GitLab variables

---

*See README.md for complete customization guide*