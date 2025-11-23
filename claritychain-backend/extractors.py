"""
File extraction utilities for various document formats.
Supports: PDF, DOCX, TXT, CSV, XLSX
"""

import io
from typing import List, Tuple
from pypdf import PdfReader
from docx import Document
import openpyxl


def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file."""
    try:
        pdf_file = io.BytesIO(file_content)
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise ValueError(f"Error extracting PDF: {str(e)}")


def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file."""
    try:
        docx_file = io.BytesIO(file_content)
        doc = Document(docx_file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    except Exception as e:
        raise ValueError(f"Error extracting DOCX: {str(e)}")


def extract_text_from_txt(file_content: bytes) -> str:
    """Extract text from TXT file."""
    try:
        text = file_content.decode('utf-8')
        return text.strip()
    except UnicodeDecodeError:
        try:
            text = file_content.decode('latin-1')
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error extracting TXT: {str(e)}")


def extract_text_from_csv(file_content: bytes) -> str:
    """Extract text from CSV file."""
    try:
        text = file_content.decode('utf-8')
        return text.strip()
    except Exception as e:
        raise ValueError(f"Error extracting CSV: {str(e)}")


def extract_text_from_xlsx(file_content: bytes) -> str:
    """Extract text from XLSX file."""
    try:
        xlsx_file = io.BytesIO(file_content)
        workbook = openpyxl.load_workbook(xlsx_file, read_only=True)
        text_parts = []

        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text_parts.append(f"Sheet: {sheet_name}\n")

            for row in sheet.iter_rows(values_only=True):
                row_text = "\t".join([str(cell) if cell is not None else "" for cell in row])
                text_parts.append(row_text)

        return "\n".join(text_parts).strip()
    except Exception as e:
        raise ValueError(f"Error extracting XLSX: {str(e)}")


def extract_text(filename: str, file_content: bytes) -> str:
    """
    Extract text from a file based on its extension.

    Args:
        filename: Name of the file (used to determine type)
        file_content: Binary content of the file

    Returns:
        Extracted text as string

    Raises:
        ValueError: If file type is unsupported or extraction fails
    """
    extension = filename.lower().split('.')[-1]

    extractors = {
        'pdf': extract_text_from_pdf,
        'docx': extract_text_from_docx,
        'txt': extract_text_from_txt,
        'csv': extract_text_from_csv,
        'xlsx': extract_text_from_xlsx,
    }

    if extension not in extractors:
        raise ValueError(f"Unsupported file type: {extension}")

    return extractors[extension](file_content)


def chunk_text(text: str, chunk_size: int = 8000, overlap: int = 500) -> List[str]:
    """
    Split text into overlapping chunks for processing.

    Args:
        text: The text to chunk
        chunk_size: Maximum size of each chunk in characters
        overlap: Number of characters to overlap between chunks

    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap

    return chunks
