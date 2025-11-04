# Save .gitlab-ci.yml configuration to a file

import os

# Write the GitLab CI/CD configuration to a file
output_path = "/tmp/.gitlab-ci.yml"

with open(output_path, 'w') as f:
    f.write(gitlab_ci_content)

print(f"✅ .gitlab-ci.yml file saved to: {output_path}")
print(f"File size: {len(gitlab_ci_content)} characters")

# Display file path for download
file_saved = True
saved_path = output_path

print("\n📦 Deployment Instructions:")
print("1. Copy the .gitlab-ci.yml file to your repository root directory")
print("2. Commit and push to GitLab")
print("3. Configure CI/CD Variables in GitLab (Settings → CI/CD → Variables):")
print("   - CRUNCH_EMAIL (masked, protected)")
print("   - CRUNCH_PASSWORD (masked, protected)")
print("   - CRUNCH_DATASET_ID or CRUNCH_DATASET_NAME")
print("4. Set up weekly schedule (CI/CD → Schedules):")
print("   - Cron pattern: 0 2 * * 1 (Monday 2 AM UTC)")
print("   - Target branch: main")
print("5. Test with manual trigger before enabling schedule")
