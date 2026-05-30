import os
import PyPDF2
import docx

def parse_resume(file_path):
    """
    Extracts text from a given .pdf or .docx resume file.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    text = ""
    
    if ext == '.pdf':
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error reading PDF: {e}")
            raise
    elif ext == '.docx':
        try:
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        except Exception as e:
            print(f"Error reading DOCX: {e}")
            raise
    else:
        raise ValueError(f"Unsupported file format: {ext}. Only .pdf and .docx are supported.")
        
    return text.strip()

if __name__ == "__main__":
    pass
