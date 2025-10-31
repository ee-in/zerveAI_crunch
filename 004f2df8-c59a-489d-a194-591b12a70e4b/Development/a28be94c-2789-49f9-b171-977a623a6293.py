"""
Generate structured JSON output of the dependency audit for downstream use
"""

import json

# Complete dependency audit data
dependency_audit = {
    "audit_metadata": {
        "pipeline_name": "Crunch.io QC Incremental Pipeline",
        "audit_date": "2025-10-21",
        "audited_by": "Dependency Audit Agent",
        "total_scripts_audited": 5,
        "total_packages_found": 4
    },
    
    "required_packages": [
        {
            "name": "crunch",
            "version": "latest",
            "version_pinned": False,
            "source": "CRAN",
            "repository": "https://cloud.r-project.org/",
            "required": True,
            "description": "Official R client for Crunch.io API",
            "purpose": "Authentication, data import, dataset upload, join operations",
            "used_in_scripts": ["01_import.R", "04_upload.R", "05_join.R"],
            "key_functions": ["login", "loadDataset", "newDataset", "webURL", "refresh", "logout"],
            "install_command": 'install.packages("crunch", repos="https://cloud.r-project.org/")',
            "transitive_dependencies": ["httr", "jsonlite", "curl", "httpcache"]
        },
        {
            "name": "dplyr",
            "version": "latest",
            "version_pinned": False,
            "source": "CRAN",
            "repository": "https://cloud.r-project.org/",
            "required": True,
            "description": "Data manipulation and transformation (tidyverse)",
            "purpose": "Data wrangling, filtering, transforming",
            "used_in_scripts": ["02_qc.R", "03_incremental.R", "04_upload.R"],
            "key_functions": ["mutate", "select", "filter", "rename", "case_when", "bind_rows", "distinct"],
            "install_command": 'install.packages("dplyr", repos="https://cloud.r-project.org/")',
            "transitive_dependencies": ["tibble", "tidyselect", "rlang", "vctrs", "pillar"]
        },
        {
            "name": "lubridate",
            "version": "latest",
            "version_pinned": False,
            "source": "CRAN",
            "repository": "https://cloud.r-project.org/",
            "required": True,
            "description": "Date and time manipulation (tidyverse)",
            "purpose": "Date arithmetic for incremental data management",
            "used_in_scripts": ["03_incremental.R"],
            "key_functions": ["days"],
            "install_command": 'install.packages("lubridate", repos="https://cloud.r-project.org/")',
            "transitive_dependencies": ["generics", "timechange"]
        },
        {
            "name": "yaml",
            "version": "latest",
            "version_pinned": False,
            "source": "CRAN",
            "repository": "https://cloud.r-project.org/",
            "required": True,
            "description": "YAML parser and emitter",
            "purpose": "Reading configuration files (pipeline_config.yml)",
            "used_in_scripts": ["01_import.R", "02_qc.R", "03_incremental.R", "04_upload.R", "05_join.R"],
            "key_functions": ["read_yaml"],
            "install_command": 'install.packages("yaml", repos="https://cloud.r-project.org/")',
            "transitive_dependencies": []
        }
    ],
    
    "packages_mentioned_but_not_found": [
        {
            "name": "crplyr",
            "found": False,
            "notes": "Not used - pipeline uses standard dplyr instead",
            "mentioned_in": "ticket"
        },
        {
            "name": "crunchy",
            "found": False,
            "notes": "Not used - may be an internal/deprecated package",
            "mentioned_in": "ticket"
        },
        {
            "name": "ygbds",
            "found": False,
            "notes": "Not found - unknown package, possibly typo or from different codebase",
            "mentioned_in": "ticket"
        }
    ],
    
    "dependency_tree": {
        "01_import.R": ["crunch", "yaml"],
        "02_qc.R": ["dplyr", "yaml"],
        "03_incremental.R": ["dplyr", "lubridate", "yaml"],
        "04_upload.R": ["crunch", "dplyr", "yaml"],
        "05_join.R": ["crunch", "yaml"]
    },
    
    "installation": {
        "r_console": [
            'install.packages("crunch", repos="https://cloud.r-project.org/")',
            'install.packages("dplyr", repos="https://cloud.r-project.org/")',
            'install.packages("lubridate", repos="https://cloud.r-project.org/")',
            'install.packages("yaml", repos="https://cloud.r-project.org/")'
        ],
        "gitlab_ci": {
            "configured": True,
            "docker_image": "r-base:4.3.1",
            "before_script": [
                "Rscript -e \"install.packages('crunch', repos='https://cloud.r-project.org/')\"",
                "Rscript -e \"install.packages('dplyr', repos='https://cloud.r-project.org/')\"",
                "Rscript -e \"install.packages('lubridate', repos='https://cloud.r-project.org/')\"",
                "Rscript -e \"install.packages('yaml', repos='https://cloud.r-project.org/')\""
            ]
        },
        "dockerfile": "RUN R -e \"install.packages(c('crunch', 'dplyr', 'lubridate', 'yaml'), repos='https://cloud.r-project.org/')\""
    },
    
    "audit_summary": {
        "total_packages": 4,
        "cran_packages": 4,
        "custom_packages": 0,
        "version_pinned_packages": 0,
        "special_installation_required": 0,
        "all_from_standard_repo": True,
        "ready_for_deployment": True
    },
    
    "recommendations": [
        "Continue using individual package installation (dplyr, lubridate) rather than full tidyverse",
        "Use latest stable versions from CRAN (no version pinning currently)",
        "All dependencies properly configured in .gitlab-ci.yml",
        "No action required - deployment ready"
    ]
}

# Print formatted JSON
print("=" * 80)
print("STRUCTURED DEPENDENCY AUDIT - JSON OUTPUT")
print("=" * 80)
print()
print(json.dumps(dependency_audit, indent=2))
print()
print("=" * 80)

# Also create a simple package list for quick reference
simple_package_list = [pkg["name"] for pkg in dependency_audit["required_packages"]]

print("\n📦 QUICK REFERENCE - Package Names Only:")
print(", ".join(simple_package_list))

print("\n✅ Audit complete - all dependencies documented in structured format")

# Store for downstream use
audit_json_output = dependency_audit
audit_package_list = simple_package_list
