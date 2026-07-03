import os
import sys
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def main():
    logging.info("BharatADAS: Initializing system launch sequence...")
    
    # Locate the streamlit app path
    app_path = os.path.join("gui", "app.py")
    if not os.path.exists(app_path):
        logging.error(f"Could not find dashboard script at {app_path}. Check your directory layout.")
        sys.exit(1)

    # Build launch command
    # Uses sys.executable to run Streamlit inside the active virtual environment automatically
    cmd = [sys.executable, "-m", "streamlit", "run", app_path]
    
    logging.info("Launching Streamlit Driver Dashboard GUI...")
    logging.info(f"Command execution: {' '.join(cmd)}")
    
    try:
        # Run subprocess and block until completion
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        logging.info("BharatADAS launcher received exit signal. Exiting.")
    except Exception as e:
        logging.error(f"Failed to launch Streamlit application: {e}")
        logging.info("Ensure all requirements are installed: pip install -r requirements.txt")

if __name__ == "__main__":
    main()
