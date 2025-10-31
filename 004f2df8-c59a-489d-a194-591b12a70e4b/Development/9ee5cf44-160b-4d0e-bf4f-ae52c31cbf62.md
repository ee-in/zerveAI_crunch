# Crunch.io QC Pipeline Template 🚀

## 🎯 Overview

This template provides a **production-ready, automated quality control (QC) pipeline** for Crunch.io streaming datasets. Clone this repository to set up weekly QC workflows with customizable rules, incremental processing, and automatic data flagging.

**Pipeline Flow**: Import → QC → Incremental Update → Upload → Join

---

## 🚀 Quick Start

### 1. Clone Template
```bash
git clone <repository-url> my-qc-pipeline
cd my-qc-pipeline
```

### 2. Configure Settings
```bash
cp config/pipeline_config.example.yml config/pipeline_config.yml
# Edit pipeline_config.yml with your dataset IDs and QC rules
```

### 3. Set GitLab CI/CD Variables
Go to **Settings → CI/CD → Variables** and add:

| Variable | Value | Masked | Protected |
|----------|-------|--------|-----------|
| `CRUNCH_EMAIL` | your.email@domain.com | ✓ | ✓ |
| `CRUNCH_PASSWORD` | your-password | ✓ | ✓ |
| `CRUNCH_DATASET_ID` | abc123-def456-... | ✗ | ✗ |
| `CRUNCH_FOLDER_NAME` | QC_Incremental_Flags | ✗ | ✗ |

### 4. Enable Scheduled Execution
1. Go to **CI/CD → Schedules**
2. Create schedule: `0 2 * * 1` (Monday 2 AM UTC)
3. Set Active: ✓

### 5. Test Pipeline
```bash
git push origin main
# Then trigger manual pipeline in GitLab UI
```

---

## 📊 Pipeline Stages

**Stage 1: Import** - Authenticate with Crunch.io and import streaming dataset

**Stage 2: QC** - Apply quality control rules and create `drop1keep0_YYYYMMDD` flag column (1=drop, 0=keep)

**Stage 3: Incremental** - Fetch previous week's data and append new rows to cumulative dataset

**Stage 4: Upload** - Upload QC flags as `QC_Flags_YYYYMMDD` dataset to Crunch.io folder

**Stage 5: Join** - Join flag column back to streaming dataset

---

## 🔧 Customization Guide

### Modify QC Rules
Edit `scripts/02_qc.R`:
```r
qc_flagged_data <- qc_input_data %>%
  mutate(
    !!flag_column_name := case_when(
      is.na(session_duration) ~ 1,        # Drop nulls
      data_quality_score < 0.6 ~ 1,       # Drop low quality
      # ADD YOUR RULES HERE
      TRUE ~ 0                            # Keep others
    )
  )
```

### Change Parameters
See `config/pipeline_config.example.yml` for all customizable options:
- Dataset IDs and folder paths
- QC logic thresholds (e.g., quality score minimum = 0.6)
- Flag column naming patterns
- Incremental lookback period (default: 1 week)

### Update Datasets
Change GitLab CI/CD variables:
- `CRUNCH_DATASET_ID` - New dataset UUID
- `CRUNCH_FOLDER_NAME` - Upload destination folder

### Change Schedule
Modify GitLab schedule or `.gitlab-ci.yml`:
- Weekly: `0 2 * * 1` (Monday 2 AM)
- Bi-weekly: `0 2 1,15 * *`
- Monthly: `0 2 1 * *`

---

## 🧪 Local Testing

### Setup
```bash
cp config/.env.example .env
# Edit .env with your credentials
```

### Run Stages
```r
# In R console
source("scripts/01_import.R")
source("scripts/02_qc.R")
source("scripts/03_incremental.R")
source("scripts/04_upload.R")
source("scripts/05_join.R")
```

---

## 📖 Documentation Files

- **config/pipeline_config.example.yml** - Full configuration reference showing all customizable parameters
- **config/.env.example** - Environment variables for local testing
- **scripts/*.R** - 5 modular R scripts for each pipeline stage

---

## 🛠️ Requirements

**GitLab**: CI/CD enabled, Docker runner  
**Crunch.io**: API access, dataset read/write permissions  
**R Packages**: `crunch`, `dplyr`, `lubridate`, `yaml`

---

## 🐛 Troubleshooting

**Authentication Failed (401)**: Verify `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` in GitLab variables

**Dataset Not Found (404)**: Confirm `CRUNCH_DATASET_ID` is correct

**Pipeline Not Running**: Check schedule is Active and on protected branch

**Join Failed**: Verify `caseID` exists in both source and target datasets

---

## 🔒 Security Best Practices

✅ **DO**: Store credentials in GitLab CI/CD variables (masked & protected)  
✅ **DO**: Use API keys instead of passwords when possible  
✅ **DO**: Enable 2FA on Crunch.io account  
✅ **DO**: Regularly rotate credentials  

❌ **DON'T**: Commit credentials to Git  
❌ **DON'T**: Share credentials via email/Slack  
❌ **DON'T**: Log credential values in scripts  

---

**Ready to automate your QC workflow?** Follow the Quick Start guide! 🚀

*Template Version: 1.0.0*