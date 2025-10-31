import requests
import os

# Get folder name from environment
target_folder_name = os.getenv("CRUNCH_FOLDER_NAME", "QC_Uploads")

# Check if authentication was successful
if not auth_success:
    print("✗ Authentication required - skipping folder creation")
    print(f"Target folder: {target_folder_name}")
    print("\nTo enable Crunch upload, set environment variables:")
    print("  - CRUNCH_EMAIL: Your Crunch.io email")
    print("  - CRUNCH_PASSWORD: Your Crunch.io password")
    print("  - CRUNCH_FOLDER_NAME: Target folder (optional, default: QC_Uploads)")
    folder_url = None
    folder_created = False
else:
    # List existing folders/projects
    projects_url = f"{api_base_url}projects/"
    headers = {"Cookie": auth_token}
    
    projects_response = requests.get(projects_url, headers=headers, timeout=30)
    
    if projects_response.status_code == 200:
        projects_data = projects_response.json()
        print(f"Found {len(projects_data.get('index', []))} existing folders/projects")
        
        # Check if target folder exists
        folder_exists = False
        folder_url = None
        
        for project_url in projects_data.get('index', []):
            project_response = requests.get(project_url, headers=headers, timeout=30)
            if project_response.status_code == 200:
                project_info = project_response.json()
                if project_info.get('name') == target_folder_name:
                    folder_exists = True
                    folder_url = project_url
                    print(f"✓ Folder '{target_folder_name}' already exists")
                    break
        
        if not folder_exists:
            # Create new folder/project
            print(f"Creating new folder: {target_folder_name}")
            create_response = requests.post(
                projects_url,
                headers=headers,
                json={"name": target_folder_name},
                timeout=30
            )
            
            if create_response.status_code in [201, 200]:
                folder_url = create_response.headers.get('Location') or create_response.json().get('self')
                print(f"✓ Folder '{target_folder_name}' created successfully")
                folder_created = True
            else:
                print(f"✗ Failed to create folder: HTTP {create_response.status_code}")
                folder_url = None
                folder_created = False
        else:
            folder_created = False
    else:
        print(f"✗ Failed to list folders: HTTP {projects_response.status_code}")
        folder_url = None
        folder_created = False

print(f"Folder URL: {folder_url}")