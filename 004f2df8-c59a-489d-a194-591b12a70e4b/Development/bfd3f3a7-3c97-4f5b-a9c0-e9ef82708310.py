# Create final documentation files
import os

template_root = "/tmp/template-repository"
config_dir = os.path.join(template_root, "config")
os.makedirs(config_dir, exist_ok=True)

# README.md
readme_content = """# Crunch.io QC Pipeline Template

## Overview
Production-ready automated QC pipeline for Crunch.io streaming datasets.

## Quick Start
1. Clone: `git clone <repo> my-qc-pipeline`
2. Configure: `cp config/pipeline_config.example.yml config/pipeline_config.yml`
3. Set GitLab Variables: CRUNCH_EMAIL, CRUNCH_PASSWORD, CRUNCH_DATASET_ID, CRUNCH_FOLDER_NAME
4. Enable Schedule: CI/CD → Schedules → `0 2 * * 1`
5. Test: Push and trigger pipeline

## Pipeline Stages
1. Import → 2. QC → 3. Incremental → 4. Upload → 5. Join

## Customization
Edit `scripts/02_qc.R` for QC rules | Update GitLab variables for datasets | See `config/pipeline_config.example.yml`

## Local Testing
`cp config/.env.example .env` then run R scripts

## Requirements
GitLab + Crunch.io + R (crunch, dplyr, lubridate, yaml)
"""

# .env.example
env_content = """# .env.example - Local Testing
CRUNCH_EMAIL=your.email@domain.com
CRUNCH_PASSWORD=your-password
CRUNCH_DATASET_ID=abc123-def456
CRUNCH_FOLDER_NAME=QC_Incremental_Flags
"""

# pipeline_config.example.yml
config_content = """# Pipeline Configuration Example
pipeline:
  name: "Crunch.io QC Pipeline"
  version: "1.0.0"

import:
  dataset:
    id: "abc123-def456-ghi789"

qc:
  flag_column:
    prefix: "drop1keep0_"
    date_format: "%Y%m%d"
  rules:
    - name: "null_session_duration"
      action: "DROP"
    - name: "low_quality_threshold"
      parameters:
        threshold: 0.6

upload:
  folder:
    name: "QC_Incremental_Flags"
  columns:
    - "caseID"
    - "drop1keep0_YYYYMMDD"

join:
  keys:
    source_key: "caseID"
    target_key: "record_id"
"""

# Write files
with open(f"{template_root}/README.md", 'w') as f:
    f.write(readme_content)
with open(f"{config_dir}/.env.example", 'w') as f:
    f.write(env_content)
with open(f"{config_dir}/pipeline_config.example.yml", 'w') as f:
    f.write(config_content)

print("✅ Documentation Complete")
print(f"  • README.md ({len(readme_content)} chars)")
print(f"  • .env.example ({len(env_content)} chars)")
print(f"  • pipeline_config.example.yml ({len(config_content)} chars)")

docs_complete = True