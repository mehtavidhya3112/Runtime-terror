import os

folders = [
    "data/generator", "data/raw", "data/processed",
    "core", "models", "api/routers", "dashboard", "tests", "scripts"
]

files = [
    "core/__init__.py", "api/__init__.py", "api/routers/__init__.py", 
    "dashboard/__init__.py", "data/generator/__init__.py"
]

print("[*] Initializing Cyber Threat Platform Workspace...")

for folder in folders:
    os.makedirs(folder, exist_ok=True)
    print(f"    [+] Created directory: {folder}/")

for file in files:
    with open(file, 'w') as f:
        pass
    print(f"    [+] Created init file: {file}")

print("\n[SUCCESS] Workspace scaffolded! You are ready to plug in the code.")