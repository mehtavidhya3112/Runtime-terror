import os
import zipfile

def zip_project(output_filename="cyber_threat_platform.zip"):
    print(f"[*] Initializing compression sequence -> {output_filename}...")
    
    # Exclude heavy or unnecessary environment files
    exclude_dirs = {'__pycache__', 'venv', '.venv', '.git', '.pytest_cache'}
    exclude_files = {output_filename, 'packager.py', 'threat.db'}
    
    # Initialize the ZIP file
    with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk('.'):
            # Filter out excluded directories in-place
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                # Skip excluded files
                if file in exclude_files or file.endswith('.pyc'):
                    continue
                    
                # Get full path and the relative path for the zip structure
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, '.')
                
                # Write to zip
                zipf.write(file_path, arcname)
                print(f"    [+] Added: {arcname}")
                
    print(f"\n[SUCCESS] Matrix compacted. '{output_filename}' is ready for deployment.")

if __name__ == "__main__":
    zip_project()