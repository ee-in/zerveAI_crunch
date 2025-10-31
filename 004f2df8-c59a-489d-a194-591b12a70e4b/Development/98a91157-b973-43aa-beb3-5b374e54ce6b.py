import pandas as pd
from datetime import datetime

# Apply QC logic to identify records to keep (0) or drop (1)
# Initialize flag column with 0 (keep by default)
qc_flagged_data = qc_input_data.copy()

# QC Rule 1: Drop records with null session_duration
has_null_session = qc_flagged_data['session_duration'].isna()

# QC Rule 2: Drop records with null data_quality_score
has_null_quality = qc_flagged_data['data_quality_score'].isna()

# QC Rule 3: Drop records with errors (has_error = True)
has_errors = qc_flagged_data['has_error'] == True

# QC Rule 4: Drop records with error response codes (4xx, 5xx)
has_error_code = qc_flagged_data['response_code'].isin([404, 500, 503])

# QC Rule 5: Drop records with low data quality score (< 0.6)
low_quality_score = qc_flagged_data['data_quality_score'] < 0.6

# Combine all QC rules (drop if any condition is met)
drop_flag = (has_null_session | has_null_quality | has_errors | has_error_code | low_quality_score).astype(int)

# Create date suffix
date_suffix = datetime.now().strftime('%Y%m%d')
flag_column_name = f'drop1keep0_{date_suffix}'

# Add flag column to dataframe
qc_flagged_data[flag_column_name] = drop_flag

# Print summary
records_to_drop = drop_flag.sum()
records_to_keep = len(qc_flagged_data) - records_to_drop

print(f'QC processing complete')
print(f'Records to keep (0): {records_to_keep}')
print(f'Records to drop (1): {records_to_drop}')
print(f'Flag column: {flag_column_name}')