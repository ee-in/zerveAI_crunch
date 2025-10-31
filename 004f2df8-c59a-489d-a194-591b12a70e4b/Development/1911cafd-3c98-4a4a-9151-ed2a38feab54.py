import requests
import json

# This block implements the join operation using Crunch.io API
# Goal: Join the drop1keep0_%date column from uploaded dataset back to original streaming dataset using caseID

print(f"=== Crunch.io Join Operation ===")
print(f"Source dataset (uploaded): {upload_dataset_name}")
print(f"Target dataset: {dataset_name}")
print(f"Join key: caseID")
print(f"Column to join: {flag_column_name}")

# Check authentication status
if not auth_success:
    print("\n✗ Authentication failed - cannot perform join operation")
    print("To complete this join, valid Crunch credentials are required.")
    print("\nPlanned API steps:")
    print("  1. GET uploaded dataset URL and variable metadata")
    print("  2. GET target streaming dataset URL")
    print("  3. Use Crunch.io's append or join mechanism to merge data")
    print("  4. Map records by caseID from source to target")
    print("  5. Add drop1keep0 column to target dataset")
    print("\nNote: Crunch.io typically uses one of these approaches:")
    print("  - Append API: Add new variables to existing dataset by matching caseID")
    print("  - Derive API: Create derived variable with join expression")
    print("  - Transform API: Use dataset transformations to merge columns")
    join_success = False
    join_details = None
else:
    # With valid authentication, perform the join
    print("\n✓ Authentication successful - proceeding with join")
    
    headers = {"Cookie": auth_token, "Content-Type": "application/json"}
    
    join_success = False
    join_details = None
    
    # Crunch.io join implementation
    # The recommended approach is to use the 'append' endpoint to add variables from one dataset to another
    # This requires both datasets to have a common identifier (caseID)
    
    try:
        if not dataset_id:
            print("  ✗ Target dataset ID not available")
        elif not dataset_upload_url:
            print("  ✗ Upload dataset URL not available")
        else:
            print(f"\nStep 1: Preparing join operation...")
            print(f"  Source: {dataset_upload_url}")
            print(f"  Target: {api_base_url}datasets/{dataset_id}/")
            
            # Get target dataset details
            target_url = f"{api_base_url}datasets/{dataset_id}/"
            target_response = requests.get(target_url, headers=headers, timeout=30)
            
            if target_response.status_code == 200:
                target_data = target_response.json()
                print(f"  ✓ Retrieved target dataset")
                
                # In Crunch.io, joining datasets typically involves:
                # 1. Using the 'batches' endpoint to upload new data
                # 2. Or using 'join' transformation in the dataset
                # 3. Or manually creating a derived variable that references both datasets
                
                # Approach: Create a batch that appends the drop column to existing records
                batches_url = f"{target_url}batches/"
                
                print(f"\nStep 2: Creating join batch...")
                
                # Create batch with conflict resolution using caseID
                batch_payload = {
                    "element": "shoji:entity",
                    "body": {
                        "source": dataset_upload_url,
                        "autorollback": True,
                        "where": {
                            "function": "==",
                            "args": [
                                {"variable": "caseID"},
                                {"variable": "caseID"}
                            ]
                        }
                    }
                }
                
                batch_response = requests.post(
                    batches_url,
                    headers=headers,
                    json=batch_payload,
                    timeout=120
                )
                
                if batch_response.status_code in [200, 201, 202]:
                    batch_url = batch_response.headers.get('Location') or batch_response.json().get('self')
                    print(f"  ✓ Join batch created: {batch_url}")
                    
                    join_success = True
                    join_details = {
                        "method": "batch_join",
                        "batch_url": batch_url,
                        "source_dataset": upload_dataset_name,
                        "target_dataset": dataset_name,
                        "join_key": "caseID",
                        "column_added": flag_column_name
                    }
                else:
                    print(f"  ✗ Failed to create batch: HTTP {batch_response.status_code}")
                    print(f"  Response: {batch_response.text[:300]}")
            else:
                print(f"  ✗ Failed to fetch target dataset: HTTP {target_response.status_code}")
                
    except Exception as e:
        print(f"\n✗ Error during join operation: {str(e)}")
        join_success = False
        join_details = None

print(f"\n=== Join Operation Status: {'SUCCESS' if join_success else 'FAILED'} ===")
