# Save R scripts to individual files in /tmp/scripts directory
# These files will be part of the template repository structure

import os

# Create directory structure
scripts_dir = "/tmp/template-repository/scripts"
os.makedirs(scripts_dir, exist_ok=True)

# Save each R script
files_created = []
for script_name, script_content in template_r_scripts.items():
    file_path = os.path.join(scripts_dir, script_name)
    with open(file_path, 'w') as _file:
        _file.write(script_content)
    files_created.append(file_path)
    print(f"✅ {script_name:<25} saved ({len(script_content)} chars)")

print(f"\n📁 {len(files_created)} R scripts saved to: {scripts_dir}")
print("\nTemplate repository structure:")
print("  scripts/")
for script_name in sorted(template_r_scripts.keys()):
    print(f"    ├── {script_name}")

# Store paths for reference
scripts_directory = scripts_dir
num_scripts_saved = len(files_created)