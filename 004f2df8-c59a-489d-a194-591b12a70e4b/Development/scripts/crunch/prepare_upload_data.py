import pandas as pd
import os

# Prepare dataset for upload: select only record_id (caseID) and drop1keep0_%date column
upload_columns = ['record_id', flag_column_name]
crunch_upload_data = cumulative_data[upload_columns].copy()

# Rename record_id to caseID for Crunch
crunch_upload_data.rename(columns={'record_id': 'caseID'}, inplace=True)

# Save to CSV for R consumption
csv_path = '/tmp/crunch_upload_data.csv'
crunch_upload_data.to_csv(csv_path, index=False)

print(f'Prepared upload data: {len(crunch_upload_data)} rows, {len(crunch_upload_data.columns)} columns')
print(f'Columns: {list(crunch_upload_data.columns)}')
print(f'Saved to: {csv_path}')
print(f'\nFirst 3 rows:')
print(crunch_upload_data.head(3))