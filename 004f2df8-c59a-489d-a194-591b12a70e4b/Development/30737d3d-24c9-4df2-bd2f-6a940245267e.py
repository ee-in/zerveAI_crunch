import pandas as pd

# Display summary of incremental update process
print('='*60)
print('INCREMENTAL UPDATE SUMMARY')
print('='*60)
print()

if historical_data_exists:
    print('✓ Historical data found')
    print(f'  Previous records: {len(previous_week_data)}')
    print(f'  New records added: {new_rows_added}')
    print(f'  Total cumulative records: {len(cumulative_data)}')
else:
    print('✓ First run - dataset initialized')
    print(f'  Initial records: {len(cumulative_data)}')
    
print()
print(f'Date column naming:')
print(f'  Current week: {flag_column_name}')
print(f'  Last week: {last_week_column}')
print()
print(f'Cumulative dataset shape: {cumulative_data.shape}')
print(f'Cumulative dataset columns: {list(cumulative_data.columns)}')