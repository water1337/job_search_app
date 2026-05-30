import os
import sys

def test_integration():
    sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
    
    # Test Resume Parser
    try:
        from resume_parser import parse_resume
        print("Resume parser imported successfully.")
    except Exception as e:
        print(f"Error importing resume_parser: {e}")
        return False
        
    # Test Scraper
    try:
        from scraper import search_jobs
        print("Scraper imported successfully.")
    except Exception as e:
        print(f"Error importing scraper: {e}")
        return False
        
    # Test AI Extractor
    try:
        from ai_extractor import extract_keywords_from_resume
        print("AI Extractor imported successfully.")
    except Exception as e:
        print(f"Error importing ai_extractor: {e}")
        return False
        
    # Test Email Sender
    try:
        from email_sender import send_job_summary
        print("Email Sender imported successfully.")
    except Exception as e:
        print(f"Error importing email_sender: {e}")
        return False
        
    # Check if we can import Main App
    try:
        import customtkinter as ctk
        # We cannot instantiate Tkinter easily in a headless environment without Xvfb or mocking
        # So we just ensure it imports cleanly
        from main import JobSearchApp
        print("Main GUI app imported successfully.")
    except Exception as e:
        print(f"Error importing main app: {e}")
        return False
        
    print("All components integrate properly.")
    return True

if __name__ == "__main__":
    if test_integration():
        print("Integration Test Passed")
        sys.exit(0)
    else:
        print("Integration Test Failed")
        sys.exit(1)
