# Save .gitlab-ci.yml and README.md to template repository root

import os

# Create template repository root
template_root = "/tmp/template-repository"
os.makedirs(template_root, exist_ok=True)

# Save .gitlab-ci.yml from previous work
ci_file_path = os.path.join(template_root, ".gitlab-ci.yml")
with open(ci_file_path, 'w') as _ci_file:
    _ci_file.write(gitlab_ci_content)
print(f"✅ .gitlab-ci.yml saved ({len(gitlab_ci_content)} chars)")

# Create comprehensive README.md
readme_content = """# Crunch.io QC Pipeline - Repository Template

## 🎯 Overview
This is a **reusable repository template** for implementing automated quality control (QC) pipelines for Crunch.io datasets. Clone this template to create custom QC pipelines with different datasets, QC rules, and schedules.

## ✨ What This Template Provides

✅ **Complete CI/CD Configuration**: `.gitlab-ci.yml` file with weekly scheduled pipeline execution  
✅ **Modular R Scripts**: 5 organized scripts in `/scripts` directory for each pipeline stage  
✅ **Documentation**: Complete setup, configuration, and deployment guides  
✅ **Configuration File**: Example config for customizable parameters (dataset IDs, QC logic, folder paths)  
✅ **Security Best Practices**: GitLab CI/CD variable management for credentials  

## 📁 Repository Structure

```
crunch-qc-pipeline-template/
├── .gitlab-ci.yml                    # CI/CD configuration
├── README.md                         # This file
├── config/
│   └── pipeline_config.example.yml  # Example configuration file
├── scripts/
│   ├── 01_import.R                  # Stage 1: Authentication & Data Import
│   ├── 02_qc.R                      # Stage 2: Apply QC Rules
│   ├── 03_incremental.R             # Stage 3: Incremental Data Management
│   ├── 04_upload.R                  # Stage 4: Upload to Crunch.io
│   └── 05_join.R                    # Stage 5: Join Back to Streaming Dataset
├── docs/
│   ├── setup_guide.md               # Initial setup instructions
│   ├── gitlab_ci_guide.md           # GitLab CI/CD configuration
│   ├── environment_variables.md     # CI/CD variables reference
│   └── customization_guide.md       # How to customize for your use case
└── .workspace/                       # Runtime workspace (auto-created)
```

## 🚀 Quick Start

### 1️⃣ Clone This Template
```bash
git clone <template-repository-url> my-qc-pipeline
cd my-qc-pipeline
```

### 2️⃣ Customize Configuration
```bash
# Copy example configuration
cp config/pipeline_config.example.yml config/pipeline_config.yml

# Edit with your settings
nano config/pipeline_config.yml
```

Key configuration parameters:
- **Dataset ID/Name**: Which Crunch.io dataset to process
- **QC Rules**: Quality control logic and thresholds
- **Upload Folder**: Where to store QC flag datasets
- **Schedule**: How often to run the pipeline

### 3️⃣ Configure GitLab CI/CD Variables

Go to your GitLab project **Settings → CI/CD → Variables** and add:

| Variable Name | Value | Masked | Protected |
|---------------|-------|--------|-----------|
| `CRUNCH_EMAIL` | Your Crunch.io email | ✓ | ✓ |
| `CRUNCH_PASSWORD` | Your Crunch.io password | ✓ | ✓ |
| `CRUNCH_DATASET_ID` | Dataset UUID | ✗ | ✗ |
| `CRUNCH_FOLDER_NAME` | Target folder name | ✗ | ✗ |

See [docs/environment_variables.md](docs/environment_variables.md) for details.

### 4️⃣ Set Up Pipeline Schedule

Go to **CI/CD → Schedules** and create a new schedule:
- **Description**: "Weekly QC Pipeline Execution"
- **Interval Pattern**: `0 2 * * 1` (Every Monday at 2 AM UTC)
- **Target Branch**: `main`
- **Active**: ✓ Enabled

### 5️⃣ Test the Pipeline

Push to GitLab and trigger a manual test:
```bash
git add .
git commit -m "Initial QC pipeline setup"
git push origin main
```

Then go to **CI/CD → Pipelines** and click **Run pipeline**.

## 📊 Pipeline Stages

The pipeline executes 5 stages sequentially:

### Stage 1: Import
- Authenticate with Crunch.io API
- Import streaming dataset
- Convert to R dataframe

### Stage 2: QC
- Apply quality control rules
- Create `drop1keep0_YYYYMMDD` flag column
- Generate QC summary statistics

### Stage 3: Incremental Update
- Fetch previous week's data
- Append new rows to cumulative dataset
- Remove duplicates

### Stage 4: Upload
- Prepare upload data (caseID + flag column)
- Upload to Crunch.io folder
- Generate dataset with name `QC_Flags_YYYYMMDD`

### Stage 5: Join
- Join flag column back to streaming dataset
- Verify join success
- Complete pipeline execution

## 🔧 Customization

### Modify QC Rules

Edit `scripts/02_qc.R` to customize quality control logic:

```r
qc_flagged_data <- crunch_data %>%
  mutate(
    !!flag_column_name := case_when(
      # Add your custom rules here
      is.na(session_duration) ~ 1,
      data_quality_score < 0.6 ~ 1,
      # ... more rules
      TRUE ~ 0
    )
  )
```

### Change Schedule

Edit schedule in GitLab UI or modify `.gitlab-ci.yml`:

| Schedule | Cron Pattern | Description |
|----------|--------------|-------------|
| Weekly (Monday) | `0 2 * * 1` | Every Monday at 2 AM UTC |
| Weekly (Sunday) | `0 2 * * 0` | Every Sunday at 2 AM UTC |
| Bi-weekly | `0 2 1,15 * *` | 1st and 15th of month |
| Monthly | `0 2 1 * *` | 1st day of month |

### Use Different Datasets

Update GitLab CI/CD variables:
- `CRUNCH_DATASET_ID`: New dataset UUID
- `CRUNCH_FOLDER_NAME`: New upload folder

### Customize Upload Format

Edit `scripts/04_upload.R` to modify:
- Dataset naming convention
- Columns to include
- Folder structure

## 📖 Documentation

Comprehensive guides in `/docs` directory:

- **[Setup Guide](docs/setup_guide.md)**: Complete initial setup instructions
- **[GitLab CI/CD Guide](docs/gitlab_ci_guide.md)**: CI/CD configuration details
- **[Environment Variables](docs/environment_variables.md)**: Required variables reference
- **[Customization Guide](docs/customization_guide.md)**: How to adapt for your use case

## ⚙️ Requirements

- **GitLab Repository**: With CI/CD enabled
- **GitLab Runner**: With Docker executor
- **Crunch.io Account**: With API access
- **R Packages**: `crunch`, `dplyr`, `lubridate`, `yaml`

## 🐛 Troubleshooting

### Authentication Failed
- Verify `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` are set correctly
- Test credentials manually in Crunch.io web interface
- Check if account requires 2FA (not supported in API)

### Dataset Not Found
- Verify `CRUNCH_DATASET_ID` matches your dataset
- Or use `CRUNCH_DATASET_NAME` (case-sensitive)
- Confirm account has access to the dataset

### Pipeline Not Running
- Verify schedule is active in **CI/CD → Schedules**
- Check cron pattern is correct
- Ensure protected variables are available on target branch

See full troubleshooting guide in documentation.

## 📝 License

[Your License Here]

## 🤝 Contributing

Contributions welcome! Please submit issues and pull requests.

## 📧 Support

For questions or issues:
1. Check [documentation](docs/)
2. Review pipeline logs in GitLab
3. Contact your organization's data team

---

**Ready to deploy your QC pipeline?** Follow the Quick Start guide above! 🚀
"""

readme_file_path = os.path.join(template_root, "README.md")
with open(readme_file_path, 'w') as _readme_file:
    _readme_file.write(readme_content)
print(f"✅ README.md saved ({len(readme_content)} chars)")

# Create config directory and save example config
config_dir = os.path.join(template_root, "config")
os.makedirs(config_dir, exist_ok=True)

# Note: The detailed config was created in previous block as markdown
# For actual file, we'll create a simplified YAML version
example_config = """# Example Pipeline Configuration
# Copy this to pipeline_config.yml and customize

# Dataset to import
import:
  dataset:
    id: "your-dataset-id-here"  # or use 'name' instead
    # name: "streaming_dataset"

# QC Rules Configuration
qc:
  flag_column:
    prefix: "drop1keep0_"
    date_format: "%Y%m%d"
  
  # Quality control thresholds (customize for your data)
  thresholds:
    quality_score_min: 0.6
    error_codes: [404, 500, 503]

# Upload Configuration
upload:
  folder:
    name: "QC_Incremental_Flags"
    create_if_missing: true

# Join Configuration
join:
  source_key: "caseID"
  target_key: "record_id"
"""

example_config_path = os.path.join(config_dir, "pipeline_config.example.yml")
with open(example_config_path, 'w') as _config_file:
    _config_file.write(example_config)
print(f"✅ pipeline_config.example.yml saved ({len(example_config)} chars)")

print(f"\n📦 Template repository created at: {template_root}")
print("\nRepository structure:")
print("  template-repository/")
print("    ├── .gitlab-ci.yml")
print("    ├── README.md")
print("    ├── config/")
print("    │   └── pipeline_config.example.yml")
print("    └── scripts/")
print("        ├── 01_import.R")
print("        ├── 02_qc.R")
print("        ├── 03_incremental.R")
print("        ├── 04_upload.R")
print("        └── 05_join.R")

template_repository_root = template_root
files_in_template = 8  # CI, README, 5 R scripts, example config