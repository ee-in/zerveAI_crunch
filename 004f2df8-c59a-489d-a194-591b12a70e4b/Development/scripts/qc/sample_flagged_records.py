import pandas as pd

# Show sample records with the flag column
print('Sample records with QC flag:')
print()
print('Records to KEEP (flag=0):')
keep_sample = qc_flagged_data[qc_flagged_data['drop1keep0_20251020'] == 0][['record_id', 'has_error', 'response_code', 'data_quality_score', 'drop1keep0_20251020']].head(3)
print(keep_sample.to_string(index=False))
print()
print('Records to DROP (flag=1):')
drop_sample = qc_flagged_data[qc_flagged_data['drop1keep0_20251020'] == 1][['record_id', 'has_error', 'response_code', 'data_quality_score', 'drop1keep0_20251020']].head(3)
print(drop_sample.to_string(index=False))