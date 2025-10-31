import os
import requests

# Crunch.io API authentication
# Get credentials from environment variables
crunch_email = os.getenv("CRUNCH_EMAIL", "")
crunch_password = os.getenv("CRUNCH_PASSWORD", "")

# Check if credentials are provided
if not crunch_email or not crunch_password:
    print("Warning: CRUNCH_EMAIL and CRUNCH_PASSWORD environment variables not set")
    print("Using placeholder credentials for demonstration")
    crunch_email = "user@example.com"
    crunch_password = "placeholder_password"

# Crunch.io API endpoint
api_base_url = "https://app.crunch.io/api/"

# Attempt authentication
try:
    response = requests.post(
        f"{api_base_url}public/login/",
        json={"email": crunch_email, "password": crunch_password},
        timeout=30
    )
    
    if response.status_code == 200:
        auth_token = response.headers.get("Set-Cookie", "")
        print("Successfully authenticated with Crunch.io API")
        auth_success = True
    else:
        print(f"Authentication failed: HTTP {response.status_code}")
        print(f"Response: {response.text[:200]}")
        auth_token = ""
        auth_success = False
        
except Exception as e:
    print(f"Authentication error: {str(e)}")
    print("Please verify your Crunch.io credentials and network connectivity")
    auth_token = ""
    auth_success = False

print(f"Authentication status: {auth_success}")
