# 📋 R Package Dependency Audit - Final Report

**Pipeline:** Crunch.io QC Incremental Pipeline  
**Date:** 2025-10-21  
**Audited By:** Dependency Audit Agent  

---

## 🎯 Executive Summary

**Total R Packages Required: 4**

All packages are standard CRAN packages - no custom repositories or special installation required.

| Package | Source | Required | Version Pinned |
|---------|--------|----------|----------------|
| crunch | CRAN | ✓ Yes | No |
| dplyr | CRAN | ✓ Yes | No |
| lubridate | CRAN | ✓ Yes | No |
| yaml | CRAN | ✓ Yes | No |

---

## 📦 Complete Package List

### 1. **crunch**
- **Description:** Official R client for Crunch.io API
- **Purpose:** Authentication, data import, dataset upload, join operations
- **Used In:** 01_import.R, 04_upload.R, 05_join.R
- **Key Functions:** `login()`, `loadDataset()`, `newDataset()`, `webURL()`, `refresh()`, `logout()`
- **Installation:** `install.packages("crunch", repos="https://cloud.r-project.org/")`

### 2. **dplyr**
- **Description:** Data manipulation and transformation (part of tidyverse)
- **Purpose:** Data wrangling, filtering, transforming
- **Used In:** 02_qc.R, 03_incremental.R, 04_upload.R
- **Key Functions:** `mutate()`, `select()`, `filter()`, `rename()`, `case_when()`, `bind_rows()`, `distinct()`
- **Installation:** `install.packages("dplyr", repos="https://cloud.r-project.org/")`

### 3. **lubridate**
- **Description:** Date and time manipulation (part of tidyverse)
- **Purpose:** Date arithmetic for incremental data management
- **Used In:** 03_incremental.R
- **Key Functions:** `days()` for date calculations
- **Installation:** `install.packages("lubridate", repos="https://cloud.r-project.org/")`

### 4. **yaml**
- **Description:** YAML parser and emitter
- **Purpose:** Reading configuration files (pipeline_config.yml)
- **Used In:** All 5 R scripts (01-05)
- **Key Functions:** `yaml::read_yaml()`
- **Installation:** `install.packages("yaml", repos="https://cloud.r-project.org/")`

---

## 🔍 Packages Mentioned in Ticket BUT NOT FOUND

The original ticket mentioned checking for these packages:

| Package | Found in Code | Notes |
|---------|---------------|-------|
| crplyr | ❌ NO | Not used - pipeline uses standard dplyr instead |
| crunchy | ❌ NO | Not used - may be an internal/deprecated package |
| ygbds | ❌ NO | Not found - unknown package, possibly typo or from different codebase |

**Conclusion:** The pipeline does NOT use these packages. The ticket may have been based on speculation or a different implementation.

---

## 🌲 Dependency Tree

```
Pipeline R Scripts
│
├── 01_import.R
│   ├── crunch
│   └── yaml
│
├── 02_qc.R
│   ├── dplyr
│   └── yaml
│
├── 03_incremental.R
│   ├── dplyr
│   ├── lubridate
│   └── yaml
│
├── 04_upload.R
│   ├── crunch
│   ├── dplyr
│   └── yaml
│
└── 05_join.R
    ├── crunch
    └── yaml
```

---

## 🔗 Transitive Dependencies

These packages are automatically installed as dependencies:

**crunch** depends on:
- httr (HTTP client)
- jsonlite (JSON parsing)
- curl (HTTP operations)
- httpcache (HTTP caching)

**dplyr** depends on:
- tibble (modern data frames)
- tidyselect (column selection)
- rlang (R metaprogramming)
- vctrs (vector types)
- pillar (formatting)

**lubridate** depends on:
- generics (generic methods)
- timechange (time zones)

**yaml** has:
- No additional dependencies (self-contained)

---

## 💾 Installation Instructions

### R Console or Rscript
```r
install.packages("crunch", repos="https://cloud.r-project.org/")
install.packages("dplyr", repos="https://cloud.r-project.org/")
install.packages("lubridate", repos="https://cloud.r-project.org/")
install.packages("yaml", repos="https://cloud.r-project.org/")
```

### GitLab CI/CD (.gitlab-ci.yml)
Already configured in the pipeline:
```yaml
before_script:
  - Rscript -e "install.packages('crunch', repos='https://cloud.r-project.org/')"
  - Rscript -e "install.packages('dplyr', repos='https://cloud.r-project.org/')"
  - Rscript -e "install.packages('lubridate', repos='https://cloud.r-project.org/')"
  - Rscript -e "install.packages('yaml', repos='https://cloud.r-project.org/')"
```

### Docker Image
```dockerfile
FROM r-base:4.3.1
RUN R -e "install.packages(c('crunch', 'dplyr', 'lubridate', 'yaml'), repos='https://cloud.r-project.org/')"
```

---

## 🏷️ Version Requirements

- **No version pinning detected** - using latest versions from CRAN
- **R Version:** R >= 3.6.0 (all packages compatible)
- **Docker Image:** r-base:4.3.1 specified in .gitlab-ci.yml
- **Recommendation:** Continue using latest stable versions

---

## ⚠️ Special Considerations

### Tidyverse Option
The pipeline uses 2 tidyverse packages (dplyr, lubridate).

**Current Approach (Recommended):**
```r
install.packages('dplyr')
install.packages('lubridate')
```
✓ Smaller installation  
✓ Faster  
✓ Only what's needed  

**Alternative (NOT Recommended):**
```r
install.packages('tidyverse')
```
✗ Installs 25+ packages  
✗ Slower installation  
✗ Larger Docker image  

---

## ✅ Audit Results

| Metric | Value |
|--------|-------|
| Total R scripts audited | 5 |
| Total packages required | 4 |
| CRAN packages | 4 (100%) |
| Custom/private packages | 0 (0%) |
| Packages with version pins | 0 (0%) |
| Special installation required | 0 (0%) |

---

## 🎉 Conclusion

✅ **All dependencies documented**  
✅ **All packages from standard CRAN repository**  
✅ **No custom repositories or special installation needed**  
✅ **GitLab CI/CD configuration already complete**  
✅ **Ready for deployment**

The pipeline has a clean, minimal dependency footprint using only well-maintained, standard R packages.
