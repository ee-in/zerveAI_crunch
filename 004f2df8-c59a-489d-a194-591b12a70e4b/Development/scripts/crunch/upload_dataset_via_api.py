import requests
import json
from datetime import datetime
import os

# Create dataset name with current date
upload_dataset_name = f"QC_Flags_{datetime.now().strftime('%Y%m%d')}"

# Check if authentication was successful
if not auth_success:
    print("✗ Authentication required - cannot upload dataset")
    print(f"Prepared dataset: {upload_dataset_name}")
    print(f"  Rows: {len(crunch_upload_data)}")
    print(f"  Columns: {list(crunch_upload_data.columns)}")
    print("\nDataset is ready for upload once valid Crunch credentials are provided.")
    upload_success_status = False
    dataset_upload_url = None
else:
    print(f"Uploading dataset: {upload_dataset_name}")
    
    # Prepare data for Crunch format
    # Crunch expects data in columnar format with metadata
    headers = {"Cookie": auth_token, "Content-Type": "application/json"}
    
    # Convert DataFrame to Crunch format
    dataset_payload = {
        "element": "shoji:entity",
        "body": {
            "name": upload_dataset_name,
            "description": f"QC flagged records with caseID and {flag_column_name}",
            "table": {
                "element": "crunch:table",
                "metadata": {},
                "data": {}
            }
        }
    }
    
    # Add column metadata
    for col in crunch_upload_data.columns:
        col_data = crunch_upload_data[col].tolist()
        dataset_payload["body"]["table"]["data"][col] = col_data
        
        # Determine column type
        if col == "caseID":
            col_type = "numeric"
            col_alias = "caseID"
        else:
            col_type = "numeric"  # drop1keep0 is numeric (0 or 1)
            col_alias = flag_column_name
        
        dataset_payload["body"]["table"]["metadata"][col] = {
            "type": col_type,
            "name": col,
            "alias": col_alias
        }
    
    # Upload dataset
    datasets_url = f"{api_base_url}datasets/"
    
    upload_response = requests.post(
        datasets_url,
        headers=headers,
        json=dataset_payload,
        timeout=120
    )
    
    if upload_response.status_code in [201, 200]:
        dataset_upload_url = upload_response.headers.get('Location') or upload_response.json().get('self')
        print(f"✓ Dataset uploaded successfully")
        print(f"  Name: {upload_dataset_name}")
        print(f"  Rows: {len(crunch_upload_data)}")
        print(f"  Columns: {list(crunch_upload_data.columns)}")
        
        # Move to folder if folder_url exists
        if folder_url:
            print(f"  Moving to folder: {target_folder_name}")
            move_response = requests.patch(
                dataset_upload_url,
                headers=headers,
                json={"project": folder_url},
                timeout=30
            )
            if move_response.status_code in [200, 204]:
                print(f"  ✓ Dataset moved to folder successfully")
        
        print(f"  URL: {dataset_upload_url}")
        upload_success_status = True
    else:
        print(f"✗ Dataset upload failed: HTTP {upload_response.status_code}")
        print(f"  Response: {upload_response.text[:200]}")
        upload_success_status = False
        dataset_upload_url = None

print(f"\nUpload status: {upload_success_status}")