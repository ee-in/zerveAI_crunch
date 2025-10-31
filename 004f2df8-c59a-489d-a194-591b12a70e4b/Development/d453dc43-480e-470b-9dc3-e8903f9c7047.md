# .env.example - Local Testing Environment Variables

Copy this file to `.env` and fill in your actual values for local testing.

**⚠️ WARNING: Never commit .env file to Git!**

---

## Crunch.io Authentication

```bash
# Your Crunch.io account email
CRUNCH_EMAIL=your.email@domain.com

# Your Crunch.io account password
CRUNCH_PASSWORD=your-secure-password
```

---

## Dataset Configuration

```bash
# Dataset UUID from Crunch.io
# Find in dataset URL: https://app.crunch.io/dataset/{DATASET_ID}/
CRUNCH_DATASET_ID=abc123-def456-ghi789-jkl012

# Alternative: Use dataset name instead of ID (case-sensitive)
# CRUNCH_DATASET_NAME=streaming_dataset
```

---

## Upload Configuration

```bash
# Target folder name for QC flag uploads
CRUNCH_FOLDER_NAME=QC_Incremental_Flags

# Crunch.io API base URL (usually don't need to change)
CRUNCH_API_BASE_URL=https://app.crunch.io/api/
```

---

## Local Testing Options

```bash
# Enable test mode (uses mock data instead of real Crunch.io)
TEST_MODE=false

# Number of records to generate in test mode
TEST_RECORDS=100
```

---

## How to Use

### 1. Copy this file
```bash
cp config/.env.example .env
```

### 2. Edit .env with your actual values
```bash
nano .env
```

### 3. Load in R scripts
```r
library(dotenv)
load_dot_env()

# Access variables
crunch_email <- Sys.getenv("CRUNCH_EMAIL")
dataset_id <- Sys.getenv("CRUNCH_DATASET_ID")
```

---

## Security Notes

✅ `.env` file is in `.gitignore` - it will NOT be committed to Git  
✅ Only use this for local development/testing  
✅ For production (GitLab CI/CD), use GitLab CI/CD Variables instead  
✅ Never share your .env file or credentials via email/Slack  
✅ Regularly rotate your Crunch.io password  

---

## GitLab CI/CD vs Local .env

**Local Development (.env file)**:
- Used when running scripts manually on your computer
- File stays on your machine, never committed to Git
- Convenient for testing and development

**GitLab CI/CD (Variables)**:
- Used when pipeline runs automatically on GitLab
- Set in: Settings → CI/CD → Variables
- Secure, encrypted, and managed by GitLab
- Can be masked and protected

**Same variable names work in both environments!**

---

*For production deployment, see GitLab CI/CD Variables documentation*