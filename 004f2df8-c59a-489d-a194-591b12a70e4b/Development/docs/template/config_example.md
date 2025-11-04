# Example Pipeline Configuration File
# config/pipeline_config.example.yml

## Purpose
This file demonstrates all customizable parameters for the Crunch.io QC Pipeline.
Copy this file to `pipeline_config.yml` and customize for your specific use case.

```yaml
# ===========================================
# Crunch.io QC Pipeline Configuration
# ===========================================

# Pipeline metadata
pipeline:
  name: "Crunch.io QC Pipeline"
  version: "1.0.0"
  description: "Weekly automated QC for streaming datasets"
  
# ===========================================
# STAGE 1: Import Configuration
# ===========================================
import:
  # Dataset identification (use ID or name, not both)
  dataset:
    # Option 1: Use dataset ID (recommended - faster and more reliable)
    id: "abc123-def456-ghi789-jkl012"
    
    # Option 2: Use dataset name (alternative)
    # name: "streaming_dataset"
  
  # Crunch.io API settings
  api:
    base_url: "https://app.crunch.io/api/"
    timeout_seconds: 300
    retry_attempts: 3
  
  # Data import options
  options:
    # Include archived records
    include_archived: false
    
    # Limit records (for testing, null = all records)
    record_limit: null
    
    # Columns to import (null = all columns)
    columns: null

# ===========================================
# STAGE 2: QC Logic Configuration
# ===========================================
qc:
  # Flag column naming pattern
  flag_column:
    # Pattern: drop1keep0_YYYYMMDD
    prefix: "drop1keep0_"
    date_format: "%Y%m%d"
  
  # QC Rules (1 = DROP, 0 = KEEP)
  rules:
    # Rule 1: Null session_duration
    - name: "null_session_duration"
      description: "Drop records with null session_duration"
      condition: "is.na(session_duration)"
      action: "DROP"  # 1
      enabled: true
    
    # Rule 2: Null data_quality_score
    - name: "null_quality_score"
      description: "Drop records with null data_quality_score"
      condition: "is.na(data_quality_score)"
      action: "DROP"  # 1
      enabled: true
    
    # Rule 3: Has errors
    - name: "has_errors"
      description: "Drop records with has_error = TRUE"
      condition: "has_error == TRUE"
      action: "DROP"  # 1
      enabled: true
    
    # Rule 4: Error response codes
    - name: "error_response_codes"
      description: "Drop records with error response codes"
      condition: "response_code %in% c(404, 500, 503)"
      action: "DROP"  # 1
      enabled: true
      parameters:
        error_codes: [404, 500, 503]
    
    # Rule 5: Low quality score threshold
    - name: "low_quality_threshold"
      description: "Drop records below quality threshold"
      condition: "data_quality_score < 0.6"
      action: "DROP"  # 1
      enabled: true
      parameters:
        threshold: 0.6
  
  # Default action for records passing all rules
  default_action: "KEEP"  # 0
  
  # QC reporting options
  reporting:
    # Print summary statistics
    print_summary: true
    
    # Save sample flagged records
    save_samples: true
    sample_size: 5

# ===========================================
# STAGE 3: Incremental Update Configuration
# ===========================================
incremental:
  # Historical data lookback period
  lookback:
    # How many weeks to look back for previous data
    weeks: 1
    
    # Date calculation method
    reference_date: "current"  # "current" or "last_run"
  
  # Data persistence
  persistence:
    # Where to store cumulative data
    storage_type: "crunch"  # "crunch", "s3", "database"
    
    # Crunch.io folder for historical data
    historical_folder: "QC_Historical_Data"
  
  # Duplicate handling
  duplicates:
    # Check for duplicate record IDs
    check_duplicates: true
    
    # Action: "keep_first", "keep_last", "remove_all"
    action: "keep_last"

# ===========================================
# STAGE 4: Upload Configuration
# ===========================================
upload:
  # Upload dataset naming pattern
  dataset_name:
    # Pattern: QC_Flags_YYYYMMDD
    prefix: "QC_Flags_"
    date_format: "%Y%m%d"
  
  # Target folder in Crunch.io
  folder:
    name: "QC_Incremental_Flags"
    
    # Create folder if it doesn't exist
    create_if_missing: true
    
    # Folder path (if nested)
    path: "/Projects/QC_Pipelines/"
  
  # Upload columns (what to include in uploaded dataset)
  columns:
    - "caseID"  # Required for join
    - "drop1keep0_YYYYMMDD"  # Flag column
  
  # Upload options
  options:
    # Replace existing dataset with same name
    replace_if_exists: false
    
    # Make dataset private
    is_private: true
    
    # Add metadata
    metadata:
      description: "Weekly QC flags for streaming dataset"
      tags: ["qc", "automated", "weekly"]

# ===========================================
# STAGE 5: Join Configuration
# ===========================================
join:
  # Source dataset (uploaded QC flags)
  source:
    # Automatically use uploaded dataset from Stage 4
    use_uploaded: true
  
  # Target dataset (streaming dataset)
  target:
    # Use same dataset as import stage
    use_import_dataset: true
  
  # Join key mapping
  keys:
    source_key: "caseID"
    target_key: "record_id"
  
  # Join type
  type: "left"  # "left", "inner", "outer"
  
  # Columns to copy from source to target
  columns:
    - "drop1keep0_YYYYMMDD"  # Flag column
  
  # Join behavior
  behavior:
    # Update existing records if they already have a flag column
    update_existing: true
    
    # Add new records from source
    add_new_records: false

# ===========================================
# Notification Configuration (Optional)
# ===========================================
notifications:
  # Email notifications
  email:
    enabled: false
    recipients:
      - "data-team@organization.com"
    on_success: false
    on_failure: true
  
  # Slack notifications
  slack:
    enabled: false
    webhook_url: "${SLACK_WEBHOOK_URL}"
    channel: "#data-pipeline-alerts"
    on_success: false
    on_failure: true

# ===========================================
# Logging Configuration
# ===========================================
logging:
  # Log level: "DEBUG", "INFO", "WARNING", "ERROR"
  level: "INFO"
  
  # Save logs to file
  save_to_file: true
  log_file: "pipeline_execution.log"
  
  # Include timestamps
  include_timestamps: true
  
  # Verbose output
  verbose: true

# ===========================================
# Performance Configuration
# ===========================================
performance:
  # Batch size for processing large datasets
  batch_size: 10000
  
  # Parallel processing
  parallel:
    enabled: false
    num_workers: 4
  
  # Memory management
  memory:
    # Clear workspace between stages
    clear_between_stages: false
    
    # Garbage collection frequency
    gc_frequency: "after_each_stage"

# ===========================================
# Testing Configuration
# ===========================================
testing:
  # Enable test mode (uses mock data)
  enabled: false
  
  # Mock data settings
  mock_data:
    num_records: 100
    error_rate: 0.15
  
  # Dry run (don't actually upload or join)
  dry_run: false
```

## Usage

### 1. Copy and Customize
```bash
cp config/pipeline_config.example.yml config/pipeline_config.yml
# Edit config/pipeline_config.yml with your values
```

### 2. Reference in Scripts
R scripts can load this configuration:
```r
# Load configuration
library(yaml)
config <- yaml::read_yaml("config/pipeline_config.yml")

# Access values
dataset_id <- config$import$dataset$id
qc_threshold <- config$qc$rules[[5]]$parameters$threshold
folder_name <- config$upload$folder$name
```

### 3. Override with Environment Variables
GitLab CI/CD variables take precedence:
```r
# Environment variable overrides config file
dataset_id <- Sys.getenv("CRUNCH_DATASET_ID", 
                         unset = config$import$dataset$id)
```

## Customization Examples

### Example 1: Change QC Threshold
```yaml
qc:
  rules:
    - name: "low_quality_threshold"
      parameters:
        threshold: 0.7  # Changed from 0.6 to 0.7
```

### Example 2: Add New QC Rule
```yaml
qc:
  rules:
    - name: "short_session_duration"
      description: "Drop sessions shorter than 30 seconds"
      condition: "session_duration < 30"
      action: "DROP"
      enabled: true
      parameters:
        min_duration: 30
```

### Example 3: Change Upload Folder
```yaml
upload:
  folder:
    name: "QC_Production_Flags"
    path: "/Production/QC/"
```

### Example 4: Enable Notifications
```yaml
notifications:
  email:
    enabled: true
    recipients:
      - "data-team@organization.com"
    on_failure: true
```

## Configuration Validation

Before running the pipeline, validate your configuration:
```bash
Rscript tests/validate_config.R config/pipeline_config.yml
```

## Best Practices

1. **Keep example file unchanged**: Always copy to `pipeline_config.yml` for customization
2. **Version control**: Commit `pipeline_config.yml` to track configuration changes
3. **Secrets**: Never commit credentials - use GitLab CI/CD variables instead
4. **Documentation**: Comment your customizations in the YAML file
5. **Testing**: Validate configuration changes with test runs before production

## Next Steps

After customizing your configuration:
1. ✓ Update R scripts to load from `config/pipeline_config.yml`
2. ✓ Test configuration with `tests/test_pipeline.R`
3. ✓ Deploy to GitLab with CI/CD variables
4. ✓ Run manual test pipeline
5. ✓ Enable scheduled execution