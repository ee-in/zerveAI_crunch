# SETUP.md - GitLab CI/CD Environment Variables Configuration

## Overview
This guide provides step-by-step instructions for configuring all required environment variables and secrets in your GitLab project to enable the automated Crunch.io QC Pipeline.

---

## Required Environment Variables

The pipeline requires the following environment variables to be configured in GitLab CI/CD settings:

### 1. **CRUNCH_API_KEY** (Required, Masked, Protected)
- **Purpose**: Crunch.io API key for authentication
- **Type**: Variable
- **Security**: ✓ Masked, ✓ Protected
- **Used in**: All stages - Authentication with Crunch.io API
- **Format**: String token (e.g., `sk_live_abc123def456...`)

⚠️ **Security Note**: This key provides full access to your Crunch.io account. Always mark as masked and protected.

### 2. **CRUNCH_DATASET_ID** (Required)
- **Purpose**: Unique identifier of the streaming dataset to import
- **Type**: Variable
- **Security**: Not masked (not sensitive)
- **Used in**: Stage 1 (Import) - Identifying which dataset to import
- **How to find**: Navigate to your dataset in Crunch.io, copy ID from URL: `https://app.crunch.io/dataset/{DATASET_ID}/`

### 3. **CRUNCH_FOLDER_PATH** (Required)
- **Purpose**: Target folder path for uploading QC flagged datasets
- **Type**: Variable
- **Default**: `/` (root folder if not provided)
- **Security**: Not masked (not sensitive)
- **Used in**: Stage 4 (Upload) - Organizing uploaded datasets
- **Note**: Pipeline will create the folder automatically if it doesn't exist

### 4. **CRUNCH_EMAIL** (Optional - for password-based authentication)
- **Purpose**: Crunch.io account email address (if not using API key)
- **Type**: Variable
- **Security**: ✓ Masked, ✓ Protected
- **Used in**: Stage 1 (Import) - Alternative authentication method

**Note**: API key authentication is strongly recommended over email/password authentication.

---

## Step-by-Step GitLab Configuration

### Step 1: Navigate to CI/CD Settings

1. Open your GitLab project in your browser
2. In the left sidebar, click **Settings** (gear icon)
3. Click **CI/CD** from the Settings menu
4. Scroll down to the **Variables** section
5. Click **Expand** next to "Variables"

---

### Step 2: Add CRUNCH_API_KEY (Masked & Protected)

1. Click the **Add variable** button
2. Fill in the form:
   - **Key**: `CRUNCH_API_KEY`
   - **Value**: Paste your Crunch.io API key
     - Obtain from Crunch.io: Account Settings → API Keys
   - **Type**: Select **Variable** (NOT File)
   - **Environment scope**: Leave as `All (default)`
   - **Flags**:
     - ☑ **Protect variable**: **CHECK THIS BOX**
     - ☑ **Mask variable**: **CHECK THIS BOX**
     - ☐ Expand variable reference: Leave unchecked
3. Click **Add variable**

**✓ Verification**: You should see `CRUNCH_API_KEY` listed with "Protected" and "Masked" badges.

---

### Step 3: Add CRUNCH_DATASET_ID

1. Click **Add variable** button
2. Fill in the form:
   - **Key**: `CRUNCH_DATASET_ID`
   - **Value**: Your dataset UUID (from Crunch.io dataset URL)
   - **Type**: **Variable**
   - **Environment scope**: `All (default)`
   - **Flags**: Leave all unchecked
3. Click **Add variable**

---

### Step 4: Add CRUNCH_FOLDER_PATH

1. Click **Add variable** button
2. Fill in the form:
   - **Key**: `CRUNCH_FOLDER_PATH`
   - **Value**: Target folder path (e.g., `/Projects/QC_Uploads/`)
   - **Type**: **Variable**
   - **Environment scope**: `All (default)`
   - **Flags**: Leave all unchecked
3. Click **Add variable**

---

### Step 5: (Optional) Add CRUNCH_EMAIL

Only if using email/password authentication instead of API key:

1. Click **Add variable** button
2. Fill in the form:
   - **Key**: `CRUNCH_EMAIL`
   - **Value**: Your Crunch.io account email
   - **Type**: **Variable**
   - **Environment scope**: `All (default)`
   - **Flags**:
     - ☑ **Protect variable**: CHECK THIS BOX
     - ☑ **Mask variable**: CHECK THIS BOX
3. Click **Add variable**

---

### Step 6: Verify Configuration

Your CI/CD Variables table should show:

| Key | Type | Protected | Masked |
|-----|------|-----------|--------|
| `CRUNCH_API_KEY` | Variable | ✓ | ✓ |
| `CRUNCH_DATASET_ID` | Variable | ✗ | ✗ |
| `CRUNCH_FOLDER_PATH` | Variable | ✗ | ✗ |
| `CRUNCH_EMAIL` (optional) | Variable | ✓ | ✓ |

---

## Variable Security Settings Explained

### Protected Variables
- **What**: Only available to protected branches (e.g., `main`, `production`)
- **Why**: Prevents credentials from being exposed in feature branches or merge requests
- **Required for**: `CRUNCH_API_KEY`, `CRUNCH_EMAIL`
- **Configuration**: Settings → Repository → Protected branches

### Masked Variables
- **What**: Values are automatically hidden in job logs (shown as `[masked]`)
- **Why**: Prevents accidental credential exposure in CI/CD logs
- **Required for**: `CRUNCH_API_KEY`, `CRUNCH_EMAIL`, `CRUNCH_PASSWORD`
- **Requirements**:
  - Minimum 8 characters
  - No spaces
  - Single-line value
  - Must be a single token

### Regular Variables
- **What**: Visible in job logs, available to all branches
- **Use for**: Non-sensitive configuration values
- **Examples**: `CRUNCH_DATASET_ID`, `CRUNCH_FOLDER_PATH`

---

## Troubleshooting

### 🔴 Authentication Failed (401 Unauthorized)

**Symptom**: Pipeline fails with "401 Unauthorized" or "Authentication failed"

**Solutions**:
1. **Verify API Key is correct**:
   - Log into Crunch.io → Account Settings → API Keys
   - Check if the key matches what's stored in GitLab
   - Generate a new key if the current one is revoked or expired
   
2. **Check variable name spelling**:
   - Must be exactly `CRUNCH_API_KEY` (case-sensitive)
   - No extra spaces before or after the value
   
3. **Verify variable is accessible**:
   - If using protected variables, pipeline must run on a protected branch
   - Check Settings → Repository → Protected branches
   
4. **Test credentials manually**:
   ```bash
   curl -H "Authorization: Bearer YOUR_API_KEY" https://app.crunch.io/api/
   ```
   Should return account information, not 401 error

5. **Check for 2FA requirements**:
   - If account has 2FA enabled, you MUST use API key
   - Email/password authentication won't work with 2FA

---

### 🔴 Variable Not Available in Job

**Symptom**: Pipeline shows "Environment variable CRUNCH_API_KEY not set" or empty value

**Solutions**:
1. **Verify variable exists**: Settings → CI/CD → Variables
2. **Check Environment scope**: Should be `All (default)`
3. **If variable is Protected**:
   - Pipeline must run on a protected branch
   - Configure protected branches: Settings → Repository → Protected branches
4. **Restart pipeline**: Variables are loaded when job starts
5. **Check for typos**: Ensure `.gitlab-ci.yml` uses correct variable name `$CRUNCH_API_KEY`

---

### 🔴 Dataset Not Found (404)

**Symptom**: Pipeline fails with "Dataset not found" or "404 Not Found"

**Solutions**:
1. **Verify CRUNCH_DATASET_ID**:
   - Open dataset in Crunch.io
   - Copy ID from URL: `https://app.crunch.io/dataset/{ID}/`
   - Compare with GitLab variable value
   
2. **Check dataset access**:
   - Log into Crunch.io with the credentials used in CI/CD
   - Ensure dataset appears in your list
   - Verify dataset is not archived or deleted
   
3. **Test API access**:
   ```bash
   curl -H "Authorization: Bearer YOUR_API_KEY" \
        https://app.crunch.io/api/datasets/YOUR_DATASET_ID/
   ```

---

### 🔴 Folder Creation Failed

**Symptom**: Pipeline fails at "Create folder" step with permission error

**Solutions**:
1. **Verify folder path format**:
   - Must start with `/` (e.g., `/Projects/QC/`)
   - Use forward slashes, not backslashes
   
2. **Check account permissions**:
   - API key must have permissions to create folders/projects
   - Test manual folder creation in Crunch.io
   
3. **Try simpler path**: Test with root folder `/` first

---

### 🔴 Masked Variable Rejected

**Symptom**: "Value does not meet masking requirements"

**Solutions**:
1. Ensure value is at least 8 characters
2. Remove spaces from beginning/end
3. Check for line breaks - value must be single line
4. If needed, use base64 encoding:
   ```bash
   echo -n "your_api_key" | base64
   ```

---

## Security Best Practices

### ✓ Do's
- ✓ Always mask API keys and passwords
- ✓ Mark production credentials as protected
- ✓ Use API keys instead of passwords
- ✓ Regularly rotate credentials
- ✓ Limit CI/CD settings access to maintainers/owners only
- ✓ Use separate credentials for dev/staging/prod
- ✓ Monitor API key usage in Crunch.io
- ✓ Revoke unused API keys immediately

### ✗ Don'ts
- ✗ Never hardcode credentials in code or `.gitlab-ci.yml`
- ✗ Never commit credentials to Git
- ✗ Don't share credentials via email/Slack
- ✗ Don't use production credentials in development branches
- ✗ Don't log credential values in scripts
- ✗ Don't store credentials in issues or merge requests

---

## Testing Your Configuration

### Quick Validation Test

1. Navigate to **CI/CD → Pipelines**
2. Click **Run pipeline**
3. Select your branch (must be protected if using protected variables)
4. Click **Run pipeline**

### Expected Success Output

```
=== STAGE 1: IMPORT ===
Authenticating with Crunch.io API...
✓ Authentication successful
Importing dataset abc123def456...
✓ Dataset loaded: streaming_dataset
✓ Imported 1,234 records
```

### Validation Checklist

Before running your first pipeline:

- [ ] `CRUNCH_API_KEY` is set, masked, and protected
- [ ] `CRUNCH_DATASET_ID` is set with correct UUID
- [ ] `CRUNCH_FOLDER_PATH` is set
- [ ] Protected branches are configured
- [ ] `.gitlab-ci.yml` file exists in repository root
- [ ] Pipeline runs on correct branch

---

## Minimum Required Configuration

**Must configure**:
1. ✅ **CRUNCH_API_KEY** (masked, protected)
2. ✅ **CRUNCH_DATASET_ID** (dataset UUID)
3. ✅ **CRUNCH_FOLDER_PATH** (defaults to `/` if omitted)

**Alternative** (not recommended):
- `CRUNCH_EMAIL` + `CRUNCH_PASSWORD` (both masked, protected) instead of API key

---

## How Variables Are Used in Pipeline

### Variable Access in R Scripts

```r
# Accessing environment variables
api_key <- Sys.getenv("CRUNCH_API_KEY")
dataset_id <- Sys.getenv("CRUNCH_DATASET_ID")
folder_path <- Sys.getenv("CRUNCH_FOLDER_PATH", unset = "/")

# Validation
if (api_key == "") {
  stop("ERROR: CRUNCH_API_KEY environment variable must be set")
}
```

### Authentication Example

```r
library(httr)

response <- POST(
  "https://app.crunch.io/api/",
  add_headers(Authorization = paste("Bearer", api_key)),
  encode = "json"
)

if (status_code(response) == 200) {
  message("✓ Authentication successful")
} else {
  stop("✗ Authentication failed - check CRUNCH_API_KEY")
}
```

---

## Next Steps

After configuration:

1. ✅ Verify all variables in Settings → CI/CD → Variables
2. ✅ Configure protected branches: Settings → Repository
3. ✅ Test pipeline with manual run
4. ✅ Set up pipeline schedule: CI/CD → Schedules
5. ✅ Monitor execution: CI/CD → Pipelines
6. ✅ Configure notifications: Settings → Integrations

---

## Additional Resources

### GitLab Documentation
- [CI/CD Variables](https://docs.gitlab.com/ee/ci/variables/)
- [Protected Branches](https://docs.gitlab.com/ee/user/project/protected_branches.html)
- [Masking Variables](https://docs.gitlab.com/ee/ci/variables/#mask-a-cicd-variable)

### Crunch.io Documentation
- [API Reference](https://crunch.io/api/reference/)
- [API Keys](https://help.crunch.io/hc/en-us/articles/api-keys)
- [Authentication](https://crunch.io/api/reference/#authentication)

---

**Last Updated**: 2025-01-21  
**Pipeline Version**: 1.0