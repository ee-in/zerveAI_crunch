import pandas as pd

# Append current week's data to historical data to create cumulative dataset
if len(previous_week_data) > 0:
    # Historical data exists - append new rows
    # Ensure columns are aligned
    cumulative_data = pd.concat([previous_week_data, qc_flagged_data], ignore_index=True)
    new_rows_added = len(qc_flagged_data)
    
    print(f'Appended {new_rows_added} new rows to historical data')
    print(f'Previous data: {len(previous_week_data)} rows')
    print(f'Current data: {len(qc_flagged_data)} rows')
    print(f'Cumulative data: {len(cumulative_data)} rows')
else:
    # First run - no historical data to append to
    cumulative_data = qc_flagged_data.copy()
    new_rows_added = len(qc_flagged_data)
    
    print(f'First run detected - initializing cumulative dataset')
    print(f'Current data: {len(qc_flagged_data)} rows')
    print(f'Cumulative data: {len(cumulative_data)} rows')

# Display column information
print(f'\nCumulative dataset columns: {list(cumulative_data.columns)}')