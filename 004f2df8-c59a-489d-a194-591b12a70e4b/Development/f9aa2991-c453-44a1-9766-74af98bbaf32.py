import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Since crunch_data is empty, create mock streaming data for QC testing
np.random.seed(42)

# Generate mock streaming dataset with typical fields
n_records = 100

# Create lists to avoid numpy array mutation issues
mock_data = {
    'record_id': list(range(1, n_records + 1)),
    'timestamp': [datetime.now() - timedelta(days=int(np.random.randint(0, 30))) for _ in range(n_records)],
    'user_id': [f'user_{np.random.randint(1000, 9999)}' for _ in range(n_records)],
    'session_duration': list(np.random.randint(1, 3600, n_records)),
    'page_views': list(np.random.randint(1, 50, n_records)),
    'has_error': list(np.random.choice([True, False], n_records, p=[0.1, 0.9])),
    'response_code': list(np.random.choice([200, 404, 500, 503], n_records, p=[0.85, 0.08, 0.05, 0.02])),
    'data_quality_score': list(np.random.uniform(0.5, 1.0, n_records))
}

# Create dataframe first
qc_input_data = pd.DataFrame(mock_data)

# Add some null values to test QC logic using dataframe operations
null_indices = np.random.choice(n_records, size=5, replace=False)
qc_input_data.loc[null_indices[0], 'session_duration'] = None
qc_input_data.loc[null_indices[1], 'data_quality_score'] = None

print(f'Generated mock data: {len(qc_input_data)} records')
print(f'Columns: {list(qc_input_data.columns)}')