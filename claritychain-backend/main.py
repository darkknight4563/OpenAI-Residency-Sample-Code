"""
ClarityChain Backend API
FastAPI application for vendor document summarization and report generation.
"""

import os
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from extractors import extract_text, chunk_text
from summarizer import summarize_chunks, get_anthropic_client
from pdf_generator import generate_pdf_report_custom, get_report_path


# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="ClarityChain API",
    description="Vendor document summarization and reporting API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for PDF downloads
reports_dir = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(reports_dir, exist_ok=True)
app.mount("/files", StaticFiles(directory=reports_dir), name="files")


# Configuration
MAX_FILES = 10
MAX_FILE_SIZE = 15 * 1024 * 1024  # 15MB in bytes
SUPPORTED_EXTENSIONS = {'pdf', 'docx', 'txt', 'csv', 'xlsx'}


# Pydantic models
class SummaryResponse(BaseModel):
    filename: str
    summary: str
    error: str = None


class PDFReportRequest(BaseModel):
    summaries: List[dict]


class HealthResponse(BaseModel):
    healthy: bool
    anthropic_key_configured: bool


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify API and configuration status.
    """
    api_key_configured = bool(os.getenv("ANTHROPIC_API_KEY"))

    return HealthResponse(
        healthy=True,
        anthropic_key_configured=api_key_configured
    )


@app.post("/api/summary")
async def generate_summaries(files: List[UploadFile] = File(...)):
    """
    Generate summaries for uploaded vendor documents.

    Args:
        files: List of uploaded files (max 10)

    Returns:
        List of summaries with filename and summary text
    """
    # Validate number of files
    if len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Too many files. Maximum {MAX_FILES} files allowed."
        )

    if len(files) == 0:
        raise HTTPException(
            status_code=400,
            detail="No files provided."
        )

    # Check if API key is configured
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="ANTHROPIC_API_KEY not configured. Please add it to your .env file."
        )

    summaries = []

    for file in files:
        try:
            # Validate file extension
            extension = file.filename.lower().split('.')[-1]
            if extension not in SUPPORTED_EXTENSIONS:
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary="",
                    error=f"Unsupported file type: {extension}"
                ))
                continue

            # Read file content
            content = await file.read()

            # Validate file size
            if len(content) > MAX_FILE_SIZE:
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary="",
                    error=f"File too large. Maximum size is 15MB."
                ))
                continue

            # Check if file is empty
            if len(content) == 0:
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary="",
                    error="File is empty."
                ))
                continue

            # Extract text
            try:
                text = extract_text(file.filename, content)
            except ValueError as e:
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary="",
                    error=str(e)
                ))
                continue

            # Check if extracted text is empty
            if not text.strip():
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary="",
                    error="No text could be extracted from the file."
                ))
                continue

            # Chunk text if needed
            chunks = chunk_text(text)

            # Generate summary
            try:
                summary = summarize_chunks(chunks, file.filename)
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary=summary
                ))
            except ValueError as e:
                summaries.append(SummaryResponse(
                    filename=file.filename,
                    summary="",
                    error=f"Summarization error: {str(e)}"
                ))

        except Exception as e:
            summaries.append(SummaryResponse(
                filename=file.filename,
                summary="",
                error=f"Unexpected error: {str(e)}"
            ))

    return summaries


@app.post("/api/report/pdf")
async def generate_pdf_report(request: PDFReportRequest):
    """
    Generate a PDF report from summaries.

    Args:
        request: PDFReportRequest containing list of summaries

    Returns:
        JSON response with PDF filename and download URL
    """
    try:
        if not request.summaries:
            raise HTTPException(
                status_code=400,
                detail="No summaries provided."
            )

        # Filter out summaries with errors
        valid_summaries = [
            s for s in request.summaries
            if s.get('summary') and not s.get('error')
        ]

        if not valid_summaries:
            raise HTTPException(
                status_code=400,
                detail="No valid summaries to include in report."
            )

        # Generate PDF
        pdf_filename = generate_pdf_report_custom(valid_summaries)

        return JSONResponse(content={
            "success": True,
            "filename": pdf_filename,
            "download_url": f"/files/{pdf_filename}"
        })

    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating PDF: {str(e)}"
        )


@app.get("/api/download/{filename}")
async def download_report(filename: str):
    """
    Download a generated report file.

    Args:
        filename: Name of the file to download

    Returns:
        File download response
    """
    file_path = get_report_path(filename)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="File not found."
        )

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/pdf'
    )


@app.get("/")
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "name": "ClarityChain API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "summary": "/api/summary",
            "pdf_report": "/api/report/pdf",
            "download": "/api/download/{filename}"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
