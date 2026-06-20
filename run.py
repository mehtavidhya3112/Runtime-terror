import subprocess
import sys
import os
import time

def main():
    print(">> Starting Cyber Threat Monitoring Platform <<")
    
    # 1. Ensure sample data exists (Mocking Phase 2 for now)
    raw_data_path = os.path.join("data", "raw", "sample_logs.csv")
    if not os.path.exists(raw_data_path):
        print("[!] sample_logs.csv not found. (Run Phase 2 Generator to build data).")
    
    # 2. Start FastAPI Backend
    print("[*] Booting FastAPI Backend on port 8000...")
    api_process = subprocess.Popen([sys.executable, "-m", "uvicorn", "api.main:app", "--reload"])
    time.sleep(3) # Wait for API to boot
    
    # 3. Start Streamlit Dashboard
    print("[*] Booting Streamlit Dashboard...")
    ui_process = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "dashboard/app.py"])
    
    try:
        api_process.wait()
        ui_process.wait()
    except KeyboardInterrupt:
        print("\n[!] Shutting down platform...")
        api_process.terminate()
        ui_process.terminate()

if __name__ == "__main__":
    main()