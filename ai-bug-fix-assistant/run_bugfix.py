#!/usr/bin/env python
"""
Production server runner for the AI Bug Fix Assistant application.
This script runs the Streamlit app on port 5000.
"""

import os
import sys
import subprocess


def main():
    """Run the Streamlit application"""
    try:
        print("=" * 60)
        print("AI Bug Fix Assistant - Streamlit + OpenAI")
        print("Access the application at: http://localhost:5000")
        print("Enter your OpenAI API key in the sidebar to get started")
        print("=" * 60)
        
        # Run Streamlit on port 5000
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "5000",
            "--server.address", "0.0.0.0",
            "--server.headless", "true"
        ])
        
    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()