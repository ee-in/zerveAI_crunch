# Deployment Guide - Crunch.io QC Pipeline Template

## Overview
This guide provides step-by-step instructions for deploying the Crunch.io QC Pipeline template to a new GitLab project and configuring it for your specific use case.

## Prerequisites

Before deploying, ensure you have:
- ✅ GitLab account with project creation permissions
- ✅ Crunch.io account with API access
- ✅ Dataset ID or name for the streaming dataset
- ✅ GitLab Runner with Docker executor enabled

## Step-by-Step Deployment

### Step 1: Create New GitLab Project

1. Log in to your GitLab instance
2. Click **New project** → **Create blank project**
3. Configure project:
   - **Project name**: `crunch-qc-pipeline`
   - **Visibility**: Private (recommended for credential security)
   - **Initialize with README**: Uncheck (we'll provide our own)
4. Click **Create project**

### Step 2: Clone Template Repository

```bash
# Clone this template
git clone <template-repository-url> crunch-qc-pipeline
cd crunch-qc-pipeline

# Remove template git history (optional)
rm -rf .git

# Initialize new repository
git init
git add .
git commit -m "Initial commit: Crunch.io QC Pipeline template"

# Add your GitLab project as remote
git remote add origin <your-gitlab-project-url>
git branch -M main
git push -u origin main
```

### Step 3: Customize Configuration

#### 3.1 Copy Example Configuration
```bash
cp config/pipeline_config.example.yml config/pipeline_config.yml
```

#### 3.2 Edit Configuration File
Open `config/pipeline_config.yml` and customize:

```yaml
# Dataset to import
import:
  dataset:
    id: "abc123-def456-ghi789"  # Your actual dataset ID

# QC Rules Configuration
qc:
  thresholds:
    quality_score_min: 0.6  # Adjust for your data
    error_codes: [404, 500, 503]  # Add/remove error codes

# Upload Configuration
upload:
  folder:
    name: "QC_MyProject_Flags"  # Customize folder name
```

#### 3.3 Commit Configuration
```bash
git add config/pipeline_config.yml
git commit -m "Add custom pipeline configuration"
git push origin main
```

### Step 4: Configure GitLab CI/CD Variables

#### 4.1 Navigate to CI/CD Settings
1. In your GitLab project, go to **Settings** → **CI/CD**
2. Expand the **Variables** section

#### 4.2 Add Required Variables

| Variable Name | Value | Type | Protected | Masked | Notes |
|---------------|-------|------|-----------|--------|-------|
| `CRUNCH_EMAIL` | your.email@company.com | Variable | ✓ | ✓ | Your Crunch.io login email |
| `CRUNCH_PASSWORD` | your-password | Variable | ✓ | ✓ | Your Crunch.io password |
| `CRUNCH_DATASET_ID` | abc123-def456 | Variable | ✗ | ✗ | Target dataset UUID |
| `CRUNCH_FOLDER_NAME` | QC_Incremental_Flags | Variable | ✗ | ✗ | Upload folder name |

**Important Security Notes:**
- Mark `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` as **Masked** and **Protected**
- Protected variables only work on protected branches (e.g., `main`)
- Never commit credentials to the repository

#### 4.3 Verify Variables
After adding all variables, verify your configuration:
- Variables should show `[masked]` for email/password
- Protected variables should have a shield icon

### Step 5: Customize R Scripts (Optional)

If you need to modify QC logic or pipeline behavior:

#### 5.1 Modify QC Rules (`scripts/02_qc.R`)
```r
# Add custom QC rule
qc_flagged_data <- crunch_data %>%
  mutate(
    !!flag_column_name := case_when(
      # Your custom rule
      custom_field < threshold ~ 1,
      
      # Existing rules...
      is.na(session_duration) ~ 1,
      # ...
      TRUE ~ 0
    )
  )
```

#### 5.2 Modify Upload Logic (`scripts/04_upload.R`)
```r
# Change upload dataset columns
upload_data <- cumulative_data %>%
  select(record_id, 
         all_of(flag_column_name),
         additional_column) %>%  # Add extra columns
  rename(caseID = record_id)
```

#### 5.3 Commit Changes
```bash
git add scripts/
git commit -m "Customize QC rules for project requirements"
git push origin main
```

### Step 6: Configure Pipeline Schedule

#### 6.1 Create Pipeline Schedule
1. Go to **CI/CD** → **Schedules**
2. Click **New schedule**
3. Configure:
   - **Description**: "Weekly QC Pipeline Execution"
   - **Interval Pattern**: `0 2 * * 1`
     - This runs every Monday at 2:00 AM UTC
     - Adjust for your timezone/requirements
   - **Cron timezone**: UTC (or your preference)
   - **Target Branch**: `main`
   - **Variables**: (Optional) Override any CI/CD variables for this schedule
   - **Active**: ✓ Enabled
4. Click **Save pipeline schedule**

#### 6.2 Common Schedule Patterns

| Frequency | Cron Pattern | Description |
|-----------|--------------|-------------|
| Weekly (Monday) | `0 2 * * 1` | Every Monday at 2 AM UTC |
| Weekly (Sunday) | `0 2 * * 0` | Every Sunday at 2 AM UTC |
| Bi-weekly | `0 2 1,15 * *` | 1st and 15th of each month |
| Monthly | `0 2 1 * *` | 1st day of each month |
| Daily (testing) | `0 2 * * *` | Every day at 2 AM UTC |

**Note:** Use [Crontab Guru](https://crontab.guru/) to validate cron patterns.

### Step 7: Test Pipeline Manually

Before enabling scheduled execution, test the pipeline manually:

#### 7.1 Trigger Manual Pipeline
1. Go to **CI/CD** → **Pipelines**
2. Click **Run pipeline**
3. Select branch: `main`
4. (Optional) Add/override variables for testing
5. Click **Run pipeline**

#### 7.2 Monitor Execution
1. Click on the running pipeline
2. Click on the `crunch_qc_weekly` job
3. Monitor real-time logs

#### 7.3 Verify Success Criteria

**Stage 1: Import**
```
=== STAGE 1: IMPORT ===
Authenticating with Crunch.io API...
✅ Authentication successful
Importing dataset...
✅ Dataset loaded: streaming_dataset
📊 Imported 1234 records with 10 columns
```

**Stage 2: QC**
```
=== STAGE 2: QC ===
Creating QC flag column: drop1keep0_20251021
📊 QC Summary:
  Total records: 1234
  Records to DROP (flag=1): 185 (15.0%)
  Records to KEEP (flag=0): 1049 (85.0%)
```

**Stage 3: Incremental Update**
```
=== STAGE 3: INCREMENTAL UPDATE ===
Looking for previous week data: drop1keep0_20251014
ℹ️  No historical data found - using current week's data only
📊 Incremental Update Summary:
  Cumulative dataset size: 1234 rows
  New rows added this week: 1234
```

**Stage 4: Upload**
```
=== STAGE 4: UPLOAD ===
📦 Preparing upload data: 1234 rows
   Columns: caseID, drop1keep0_20251021
📤 Uploading dataset: QC_Flags_20251021
✅ Dataset uploaded successfully
```

**Stage 5: Join**
```
=== STAGE 5: JOIN ===
Joining drop1keep0_20251021 to streaming dataset...
🔗 Executing batch join operation...
✅ Join complete - column drop1keep0_20251021 added to streaming_dataset
```

### Step 8: Verify Results in Crunch.io

#### 8.1 Check Uploaded Dataset
1. Log in to Crunch.io
2. Navigate to folder: `QC_Incremental_Flags`
3. Find dataset: `QC_Flags_YYYYMMDD`
4. Verify:
   - Contains `caseID` column
   - Contains `drop1keep0_YYYYMMDD` column
   - Record count matches pipeline logs

#### 8.2 Check Streaming Dataset
1. Open your streaming dataset in Crunch.io
2. Look for new column: `drop1keep0_YYYYMMDD`
3. Verify:
   - Column exists
   - Contains values 0 (keep) and 1 (drop)
   - Distribution matches QC summary

### Step 9: Enable Scheduled Execution

Once manual testing is successful:

1. Go to **CI/CD** → **Schedules**
2. Find your schedule
3. Ensure **Active** is enabled
4. (Optional) Click **Play** to test scheduled trigger
5. Monitor upcoming scheduled runs

### Step 10: Configure Notifications (Optional)

#### 10.1 GitLab Email Notifications
1. Go to **Settings** → **Integrations**
2. Configure **Pipeline emails**
3. Add recipient emails
4. Select notification triggers:
   - ✓ Pipeline failed
   - ✗ Pipeline success (optional)

#### 10.2 Slack Integration (Optional)
1. Create Slack webhook URL
2. Add as CI/CD variable: `SLACK_WEBHOOK_URL`
3. Modify `.gitlab-ci.yml` to include Slack notifications:

```yaml
after_script:
  - |
    if [ "$CI_JOB_STATUS" == "failed" ]; then
      curl -X POST -H 'Content-type: application/json' \
      --data '{"text":"Pipeline failed: '"$CI_PIPELINE_URL"'"}' \
      $SLACK_WEBHOOK_URL
    fi
```

## Troubleshooting Deployment Issues

### Issue: Authentication Failed
**Symptoms:** Pipeline fails at Stage 1 with authentication error

**Solutions:**
1. Verify `CRUNCH_EMAIL` and `CRUNCH_PASSWORD` are set correctly
2. Test credentials in Crunch.io web interface
3. Check if account requires 2FA (not supported in API auth)
4. Ensure variables are marked as masked and protected

### Issue: Dataset Not Found
**Symptoms:** Pipeline fails with "Dataset not found" error

**Solutions:**
1. Verify `CRUNCH_DATASET_ID` is correct (check Crunch.io URL)
2. Ensure account has access to the dataset
3. Try using `CRUNCH_DATASET_NAME` instead of ID
4. Check dataset is not archived or deleted

### Issue: Schedule Not Running
**Symptoms:** Scheduled pipeline doesn't trigger at expected time

**Solutions:**
1. Verify schedule is **Active** (enabled)
2. Check cron pattern is correct using crontab.guru
3. Ensure target branch is correct (usually `main`)
4. Verify protected variables are available on target branch
5. Check GitLab Runner is active and available

### Issue: Job Timeout
**Symptoms:** Pipeline job times out after 30 minutes

**Solutions:**
1. Increase timeout in `.gitlab-ci.yml`:
   ```yaml
   timeout: 60m  # Change from 30m to 60m
   ```
2. Optimize R scripts for performance
3. Consider processing data in batches

### Issue: Package Installation Fails
**Symptoms:** R package installation fails in `before_script`

**Solutions:**
1. Check R package repository is accessible
2. Add retry logic to package installation:
   ```yaml
   retry:
     max: 2
   ```
3. Consider using a custom Docker image with pre-installed packages

## Post-Deployment Checklist

- [ ] GitLab project created and repository pushed
- [ ] Configuration file customized (`config/pipeline_config.yml`)
- [ ] All CI/CD variables configured (email, password, dataset ID)
- [ ] R scripts customized for specific requirements (if needed)
- [ ] Pipeline schedule created and configured
- [ ] Manual pipeline test completed successfully
- [ ] Results verified in Crunch.io (uploaded dataset and joined column)
- [ ] Schedule enabled for automatic execution
- [ ] Notifications configured (email/Slack)
- [ ] Documentation updated with project-specific details
- [ ] Team members informed of deployment

## Next Steps

After successful deployment:

1. **Monitor First Scheduled Run**
   - Check logs for any issues
   - Verify results in Crunch.io
   
2. **Document Customizations**
   - Update README with project-specific information
   - Document any custom QC rules
   
3. **Set Up Monitoring**
   - Configure alerts for pipeline failures
   - Set up dashboard for QC metrics
   
4. **Regular Maintenance**
   - Review QC thresholds quarterly
   - Update R packages periodically
   - Rotate credentials as per security policy

## Support

For additional help:
- Review [GitLab CI/CD documentation](https://docs.gitlab.com/ee/ci/)
- Check [Crunch.io API docs](https://crunch.io/api/reference/)
- Contact your organization's data team

---

**Congratulations! Your Crunch.io QC Pipeline is now deployed and running automatically.** 🎉