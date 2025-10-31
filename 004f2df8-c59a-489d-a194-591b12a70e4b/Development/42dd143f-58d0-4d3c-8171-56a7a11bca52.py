import pandas as pd

# Generate QC summary report
print('='*50)
print('QC PROCESSING SUMMARY REPORT')
print('='*50)
print()
print(f'Total records processed: {len(qc_flagged_data)}')
print(f'Records to keep (flag=0): {(qc_flagged_data["drop1keep0_20251020"] == 0).sum()}')
print(f'Records to drop (flag=1): {(qc_flagged_data["drop1keep0_20251020"] == 1).sum()}')
print()
print('Breakdown by QC rule:')
print(f'  - Null session_duration: {has_null_session.sum()}')
print(f'  - Null data_quality_score: {has_null_quality.sum()}')
print(f'  - Has errors (has_error=True): {has_errors.sum()}')
print(f'  - Error response codes (4xx/5xx): {has_error_code.sum()}')
print(f'  - Low quality score (<0.6): {low_quality_score.sum()}')