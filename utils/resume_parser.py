"""
Resume parsing utilities.

Supports PDF, DOCX, TXT, and image-based resumes with OCR.
"""

import io
from typing import Optional

import pdfplumber
from docx import Document
from PIL import Image

from .common import clean_text

# OCR support - pytesseract (optional, gracefully degrades if not installed)
try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

# PDF to image conversion for scanned PDFs (optional)
try:
    from pdf2image import convert_from_bytes
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False


def parse_resume_from_image(file) -> tuple[str, Optional[str]]:
    """
    Extract text from an image file using OCR (Tesseract).
    
    Args:
        file: Uploaded image file object (PNG, JPG, JPEG, etc.)
        
    Returns:
        Tuple of (extracted_text, error_message)
    """
    if not OCR_AVAILABLE:
        return "", "OCR is not available. Please install pytesseract: pip install pytesseract\nAnd install Tesseract OCR on your system:\n- macOS: brew install tesseract\n- Ubuntu: sudo apt-get install tesseract-ocr\n- Windows: https://github.com/UB-Mannheim/tesseract/wiki"
    
    try:
        # Open image using PIL
        image = Image.open(file)
        
        # Convert to RGB if necessary (handles RGBA, grayscale, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Perform OCR
        text = pytesseract.image_to_string(image)
        
        if not text.strip():
            return "", "No text could be extracted from this image. Please ensure the image is clear and contains readable text."
        
        return text.strip(), None
    except pytesseract.TesseractNotFoundError:
        return "", "Tesseract OCR is not installed. Please install it:\n- macOS: brew install tesseract\n- Ubuntu: sudo apt-get install tesseract-ocr\n- Windows: https://github.com/UB-Mannheim/tesseract/wiki"
    except Exception as e:
        return "", f"Failed to extract text from image: {str(e)}. Please try a different image or paste text directly."


def parse_resume_from_pdf(file) -> tuple[str, Optional[str]]:
    """
    Extract text from a PDF file using pdfplumber.
    Falls back to OCR if no text is found (scanned PDF).
    
    Args:
        file: Uploaded PDF file object
        
    Returns:
        Tuple of (extracted_text, error_message)
    """
    try:
        text_parts = []
        pdf_bytes = file.read()
        file.seek(0)  # Reset file pointer
        
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        # If text was extracted, return it
        if text_parts:
            return "\n\n".join(text_parts), None
        
        # No text found - try OCR if available
        if OCR_AVAILABLE and PDF2IMAGE_AVAILABLE:
            try:
                # Convert PDF pages to images
                images = convert_from_bytes(pdf_bytes)
                ocr_text_parts = []
                
                for i, image in enumerate(images):
                    page_text = pytesseract.image_to_string(image)
                    if page_text.strip():
                        ocr_text_parts.append(page_text.strip())
                
                if ocr_text_parts:
                    return "\n\n".join(ocr_text_parts), None
                else:
                    return "", "No text could be extracted from this scanned PDF even with OCR. Please ensure the document is readable."
            except Exception as ocr_error:
                return "", f"PDF appears to be scanned. OCR failed: {str(ocr_error)}. Please try uploading the document as an image or paste text directly."
        
        # OCR not available
        ocr_msg = ""
        if not OCR_AVAILABLE:
            ocr_msg = " Install pytesseract for OCR support."
        if not PDF2IMAGE_AVAILABLE:
            ocr_msg += " Install pdf2image for scanned PDF support."
        
        return "", f"No text could be extracted from this PDF. It may be scanned/image-based.{ocr_msg} Please upload an image of the resume or paste text directly."
    
    except Exception as e:
        return "", f"Failed to parse PDF: {str(e)}. Please try a different format or paste text directly."


def parse_resume_from_docx(file) -> tuple[str, Optional[str]]:
    """
    Extract text from a DOCX file using python-docx.
    
    Args:
        file: Uploaded DOCX file object
        
    Returns:
        Tuple of (extracted_text, error_message)
    """
    try:
        doc = Document(file)
        paragraphs = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                # Clean each paragraph of problematic characters
                cleaned = clean_text(text)
                if cleaned.strip():
                    paragraphs.append(cleaned)
        
        if not paragraphs:
            return "", "No text found in DOCX file. Please check the file content."
        
        return "\n\n".join(paragraphs), None
    except Exception as e:
        return "", f"Failed to parse DOCX: {str(e)}. Please try a different format or paste text directly."


def parse_resume_from_text(file) -> tuple[str, Optional[str]]:
    """
    Extract text from a TXT file.
    
    Args:
        file: Uploaded TXT file object
        
    Returns:
        Tuple of (extracted_text, error_message)
    """
    try:
        content = file.read()
        if isinstance(content, bytes):
            content = content.decode("utf-8", errors="ignore")
        return content, None
    except Exception as e:
        return "", f"Failed to read text file: {str(e)}."


def parse_resume(file) -> tuple[str, Optional[str]]:
    """
    Parse resume from uploaded file (PDF, DOCX, TXT, or image).
    
    Args:
        file: Streamlit uploaded file object
        
    Returns:
        Tuple of (extracted_text, error_message)
    """
    if file is None:
        return "", "No file uploaded."
    
    filename = file.name.lower()
    
    # Image formats supported for OCR
    image_extensions = (".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp", ".webp")
    
    if filename.endswith(".pdf"):
        return parse_resume_from_pdf(file)
    elif filename.endswith(".docx"):
        return parse_resume_from_docx(file)
    elif filename.endswith(".txt"):
        return parse_resume_from_text(file)
    elif filename.endswith(image_extensions):
        return parse_resume_from_image(file)
    else:
        return "", "Unsupported file format. Please upload PDF, DOCX, TXT, or image (PNG/JPG/JPEG)."


def is_ocr_available() -> bool:
    """Check if OCR is available."""
    return OCR_AVAILABLE

