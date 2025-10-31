# GitLab CI/CD Configuration for Crunch.io QC Pipeline

## Overview
This GitLab CI/CD configuration runs the 5-stage Crunch.io QC pipeline on a weekly schedule using R and the crunch package.

## Configuration File: `.gitlab-ci.yml`

The pipeline uses:
- **R environment** for executing the pipeline
- **crunch package** for Crunch.io API interactions
- **GitLab CI/CD variables** for secure credential management
- **Cron schedule** for weekly execution

## Required GitLab CI/CD Variables

Configure these in your GitLab project settings (Settings → CI/CD → Variables):

| Variable Name | Type | Masked | Protected | Description |
|--------------|------|--------|-----------|-------------|
| `CRUNCH_EMAIL` | Variable | Yes | Yes | Crunch.io account email |
| `CRUNCH_PASSWORD` | Variable | Yes | Yes | Crunch.io account password |
| `CRUNCH_DATASET_ID` | Variable | No | No | Streaming dataset ID (or use CRUNCH_DATASET_NAME) |
| `CRUNCH_DATASET_NAME` | Variable | No | No | Streaming dataset name (alternative to ID) |

## Pipeline Schedule Setup

1. Navigate to **CI/CD → Schedules** in your GitLab project
2. Click **New schedule**
3. Configure:
   - **Description**: "Weekly QC Pipeline Execution"
   - **Interval Pattern**: Custom (`0 2 * * 1`)
     - Runs every Monday at 2:00 AM UTC
     - Adjust as needed for your timezone
   - **Target Branch**: `main` (or your default branch)
   - **Active**: ✓ Enabled

## Cron Schedule Patterns

| Pattern | Description | Use Case |
|---------|-------------|----------|
| `0 2 * * 1` | Every Monday at 2:00 AM | Weekly (recommended) |
| `0 2 * * 0` | Every Sunday at 2:00 AM | Weekly (weekend) |
| `0 2 1 * *` | 1st day of month at 2:00 AM | Monthly |
| `0 2 1,15 * *` | 1st and 15th at 2:00 AM | Bi-weekly |

## CI/CD Pipeline Stages

The `.gitlab-ci.yml` file defines a single job that executes all 5 stages:

1. **Import**: Authenticate and import streaming dataset from Crunch.io
2. **QC**: Apply quality control rules and create drop1keep0_YYYYMMDD flag column
3. **Update**: Fetch previous week's data and append new rows to cumulative dataset
4. **Upload**: Upload QC flagged dataset to Crunch.io folder
5. **Join**: Join flag column back to streaming dataset via Batch API

## How It Works

1. **Trigger**: GitLab cron schedule triggers the pipeline weekly
2. **Environment Setup**: Runner installs R and required packages
3. **Credentials**: GitLab injects CI/CD variables as environment variables
4. **Execution**: R script runs the 5-stage pipeline
5. **Artifacts**: Logs and output files are stored for review
6. **Notifications**: Job status sent via GitLab notifications

## Success Criteria

✅ Valid `.gitlab-ci.yml` file created
✅ R environment setup with crunch package installation
✅ Authentication using GitLab CI/CD variables
✅ All 5 pipeline stages execute sequentially
✅ Weekly cron schedule configured
✅ Artifacts and logs preserved for debugging

## Monitoring & Troubleshooting

- **View Pipeline Runs**: CI/CD → Pipelines
- **Check Logs**: Click on job → View logs
- **Failed Authentication**: Verify CRUNCH_EMAIL and CRUNCH_PASSWORD variables
- **Missing Dataset**: Check CRUNCH_DATASET_ID or CRUNCH_DATASET_NAME variable
- **Schedule Not Running**: Verify schedule is active and cron pattern is correct

## Security Best Practices

- ✓ Use masked variables for credentials
- ✓ Mark sensitive variables as protected
- ✓ Restrict protected branches to maintainers only
- ✓ Enable pipeline approval for production environments
- ✓ Review pipeline logs for exposed secrets
