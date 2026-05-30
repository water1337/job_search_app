from google import genai
import os

def extract_keywords_from_resume(resume_text):
    """
    Uses Google's Gemini API to extract core technical skills and suitable job titles.
    Ensures the extraction strictly represents the actual experience level without inflating past roles into lead positions.
    """
    
    # Needs GEMINI_API_KEY environment variable set
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY environment variable not set."
        
    try:
        # Set up the new client using the API key
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        Analyze the following resume text and extract the core technical skills and suitable job titles.
        
        Strict rules:
        1. Ensure the extracted job titles strictly represent the actual experience level described in the resume.
        2. DO NOT inflate past roles into lead, senior, or manager positions if the experience does not explicitly justify it.
        3. Output the result as a simple comma-separated list of keywords and job titles. Do not include any intro, outro, bullet points, or markdown formatting. Just the comma-separated keywords.
        
        Resume text:
        {resume_text}
        """
        
        # Request the summary using the new syntax and an updated model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return f"Error: {e}"

if __name__ == "__main__":
    pass