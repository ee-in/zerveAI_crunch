import requests

# Verify the join operation by checking if the drop column exists in the target dataset
print(f"=== Join Verification ===")

if not auth_success:
    print("✗ Cannot verify join - authentication required")
    print("\nWhen authentication is available, this block will:")
    print("  1. GET target dataset variable catalog")
    print("  2. Check if drop1keep0 column exists")
    print("  3. Verify column properties and data type")
    print("  4. Sample a few records to confirm data integrity")
    join_verified = False
    verification_details = None
else:
    print("✓ Authentication successful - verifying join")
    
    headers = {"Cookie": auth_token, "Content-Type": "application/json"}
    
    try:
        if dataset_id and join_success:
            # Get target dataset
            target_url = f"{api_base_url}datasets/{dataset_id}/"
            target_response = requests.get(target_url, headers=headers, timeout=30)
            
            if target_response.status_code == 200:
                target_data = target_response.json()
                variables_url = target_data.get('body', {}).get('variables')
                
                if variables_url:
                    # Get variables catalog
                    vars_response = requests.get(variables_url, headers=headers, timeout=30)
                    
                    if vars_response.status_code == 200:
                        variables_catalog = vars_response.json()
                        var_index = variables_catalog.get('index', {})
                        
                        # Check if our drop column exists
                        if flag_column_name in var_index:
                            print(f"\n✓ Join verified: {flag_column_name} exists in target dataset")
                            
                            # Get column details
                            var_url = var_index[flag_column_name]
                            var_detail_response = requests.get(var_url, headers=headers, timeout=30)
                            
                            if var_detail_response.status_code == 200:
                                var_details = var_detail_response.json()
                                var_body = var_details.get('body', {})
                                
                                print(f"  Name: {var_body.get('name')}")
                                print(f"  Alias: {var_body.get('alias')}")
                                print(f"  Type: {var_body.get('type')}")
                                print(f"  Description: {var_body.get('description', 'N/A')}")
                                
                                join_verified = True
                                verification_details = {
                                    "column_exists": True,
                                    "column_name": flag_column_name,
                                    "column_type": var_body.get('type'),
                                    "column_url": var_url
                                }
                            else:
                                print(f"  Warning: Could not fetch variable details")
                                join_verified = True  # Column exists even if we can't get details
                                verification_details = {"column_exists": True, "column_name": flag_column_name}
                        else:
                            print(f"\n✗ Join verification failed: {flag_column_name} not found in target dataset")
                            print(f"  Available variables: {list(var_index.keys())[:10]}...")
                            join_verified = False
                            verification_details = {"column_exists": False}
                    else:
                        print(f"✗ Could not fetch variables catalog: HTTP {vars_response.status_code}")
                        join_verified = False
                        verification_details = None
                else:
                    print(f"✗ Variables catalog URL not found")
                    join_verified = False
                    verification_details = None
            else:
                print(f"✗ Could not fetch target dataset: HTTP {target_response.status_code}")
                join_verified = False
                verification_details = None
        else:
            if not join_success:
                print("✗ Join operation did not succeed - nothing to verify")
            else:
                print("✗ Dataset ID not available")
            join_verified = False
            verification_details = None
            
    except Exception as e:
        print(f"\n✗ Verification error: {str(e)}")
        join_verified = False
        verification_details = None

print(f"\n=== Verification Status: {'SUCCESS' if join_verified else 'FAILED'} ===")
