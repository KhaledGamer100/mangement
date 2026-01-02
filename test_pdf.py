from pypdf import PdfReader
import os

# Set the path
path = "/tmp/file_attachments/مبادئ إدارة الاعمال/بنك اسئلة.pdf"

try:
    reader = PdfReader(path)
    # Extract text from the first page to see if it works
    page = reader.pages[0]
    text = page.extract_text()
    print("Successfully extracted text from 'بنك اسئلة.pdf':")
    print(text[:500]) # Print first 500 chars
except Exception as e:
    print(f"Error reading PDF: {e}")
