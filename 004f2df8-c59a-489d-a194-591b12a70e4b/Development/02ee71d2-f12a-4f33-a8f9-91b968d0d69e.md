# Crunch.io QC Pipeline - Repository Template

## Overview
This is a reusable repository template for implementing automated quality control (QC) pipelines for Crunch.io datasets. Clone this template to create custom QC pipelines with different datasets, QC rules, and schedules.

## What This Template Provides

✅ **Complete CI/CD Configuration**: `.gitlab-ci.yml` file with weekly scheduled pipeline execution
✅ **R Scripts**: Modular R scripts organized in `/scripts` directory for each pipeline stage
✅ **Documentation**: Complete setup, configuration, and deployment guides
✅ **Configuration File**: Example config for customizable parameters (dataset IDs, QC logic, folder paths)
✅ **Security Best Practices**: GitLab CI/CD variable management for credentials

## Repository Structure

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
└── tests/
    └── test_pipeline.R              # Test script for validation

```

## Quick Start

### 1. Clone This Template
```bash
git clone <template-repository-url>
cd crunch-qc-pipeline-template
```

### 2. Customize Configuration
Copy and edit the example configuration:
```bash
cp config/pipeline_config.example.yml config/pipeline_config.yml
# Edit config/pipeline_config.yml with your dataset IDs, QC rules, etc.
```

### 3. Configure GitLab CI/CD Variables
In your GitLab project, go to **Settings → CI/CD → Variables** and add:
- `CRUNCH_EMAIL` (masked, protected)
- `CRUNCH_PASSWORD` (masked, protected)
- `CRUNCH_DATASET_ID` or `CRUNCH_DATASET_NAME`
- `CRUNCH_FOLDER_NAME` (optional)

### 4. Set Up Pipeline Schedule
Go to **CI/CD → Schedules** and create a weekly schedule:
- **Cron pattern**: `0 2 * * 1` (Monday 2 AM UTC)
- **Target branch**: `main`
- **Active**: ✓ Enabled

### 5. Test the Pipeline
Run a manual test:
```bash
# Push .gitlab-ci.yml to GitLab
git add .gitlab-ci.yml
git commit -m "Add CI/CD configuration"
git push origin main

# Trigger manual pipeline in GitLab UI
```

## Pipeline Stages

The pipeline executes 5 stages sequentially:

1. **Import**: Authenticate with Crunch.io and import streaming dataset
2. **QC**: Apply quality control rules and create drop1keep0_YYYYMMDD flag column
3. **Incremental Update**: Fetch previous week's data and append new rows
4. **Upload**: Upload QC flagged dataset to Crunch.io folder
5. **Join**: Join flag column back to streaming dataset

## Customization

### Modify QC Rules
Edit `scripts/02_qc.R` to customize quality control logic:
- Change null value handling
- Add/remove business rules
- Adjust quality score thresholds
- Modify flag column naming

### Change Schedule
Edit `.gitlab-ci.yml` schedule configuration or update in GitLab UI:
- Weekly: `0 2 * * 1` (Monday 2 AM)
- Bi-weekly: `0 2 1,15 * *` (1st and 15th)
- Monthly: `0 2 1 * *` (1st of month)

### Use Different Datasets
Update GitLab CI/CD variables:
- `CRUNCH_DATASET_ID`: Target dataset UUID
- `CRUNCH_FOLDER_NAME`: Upload destination folder

### Customize Scripts
All R scripts in `/scripts` directory are modular and can be modified independently.

## Documentation

- **[Setup Guide](docs/setup_guide.md)**: Complete initial setup instructions
- **[GitLab CI/CD Guide](docs/gitlab_ci_guide.md)**: CI/CD configuration details
- **[Environment Variables](docs/environment_variables.md)**: Required variables reference
- **[Customization Guide](docs/customization_guide.md)**: How to adapt for your use case

## Requirements

- GitLab repository with CI/CD enabled
- GitLab Runner with Docker executor
- Crunch.io account with API access
- R environment with packages: `crunch`, `dplyr`, `lubridate`

## Support & Troubleshooting

See [docs/troubleshooting.md](docs/troubleshooting.md) for common issues and solutions.

## License

[Your License Here]

## Contributing

[Contribution guidelines if applicable]