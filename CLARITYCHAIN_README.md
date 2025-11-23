# ClarityChain - Vendor Summary Web App

An AI-powered web application for analyzing vendor documents and generating comprehensive summary reports using Claude AI.

## Overview

ClarityChain helps procurement teams quickly analyze vendor documents by:
- Extracting text from multiple file formats (PDF, DOCX, TXT, CSV, XLSX)
- Generating AI-powered summaries focused on procurement decisions
- Creating professional PDF reports with all summaries

## Features

- **Multi-Format Support**: PDF, DOCX, TXT, CSV, XLSX
- **Batch Processing**: Analyze up to 10 documents at once
- **AI-Powered Analysis**: Uses Claude 3.5 Sonnet for intelligent summarization
- **Procurement Focus**: Summaries highlight pricing, terms, capabilities, and compliance
- **PDF Reports**: Generate downloadable reports with all summaries
- **Modern Dark UI**: Clean, professional interface

## Project Structure

```
OpenAI-Residency-Sample-Code/
├── claritychain-backend/         # FastAPI backend
│   ├── main.py                   # API endpoints
│   ├── extractors.py             # File text extraction
│   ├── summarizer.py             # Claude AI integration
│   ├── pdf_generator.py          # PDF report generation
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variable template
│   ├── .gitignore                # Git ignore rules
│   └── reports/                  # Generated PDF reports
│
└── clarity/                      # Frontend
    └── index.html                # Web interface
```

## Prerequisites

- Python 3.8 or higher
- Anthropic API key (get one at https://console.anthropic.com/settings/keys)
- Modern web browser

## Installation & Setup

### 1. Backend Setup

```bash
# Navigate to backend directory
cd claritychain-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from template
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=your-actual-api-key-here
```

### 2. Get Your Anthropic API Key

1. Visit https://console.anthropic.com/settings/keys
2. Create a new API key
3. Copy the key and add it to your `.env` file

**SECURITY WARNING**: Never commit your `.env` file or API keys to git!

### 3. Start the Backend

```bash
# Make sure you're in claritychain-backend directory with venv activated
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 4. Start the Frontend

Open a new terminal window:

```bash
# Navigate to frontend directory
cd clarity

# Start a simple HTTP server
# Python 3:
python -m http.server 3001

# Or use any other static file server
```

### 5. Open the Application

Visit http://localhost:3001 in your web browser.

## Usage

### Generating Summaries

1. Click "Choose Files" and select up to 10 vendor documents
2. Supported formats: PDF, DOCX, TXT, CSV, XLSX
3. Each file must be under 15MB
4. Click "Generate Summaries"
5. Wait for Claude AI to analyze the documents
6. View summaries displayed on the page

### Creating PDF Reports

1. After generating summaries, click "Download PDF Report"
2. The system will create a formatted PDF with all summaries
3. Click the download link to save the report

## API Documentation

### Health Check
```
GET /health
```
Returns API status and configuration info.

### Generate Summaries
```
POST /api/summary
Content-Type: multipart/form-data

Parameters:
- files: List of files (max 10, each max 15MB)

Response:
[
  {
    "filename": "vendor-proposal.pdf",
    "summary": "AI-generated summary...",
    "error": null
  }
]
```

### Generate PDF Report
```
POST /api/report/pdf
Content-Type: application/json

Body:
{
  "summaries": [
    {"filename": "doc.pdf", "summary": "..."}
  ]
}

Response:
{
  "success": true,
  "filename": "claritychain-report-{uuid}.pdf",
  "download_url": "/files/claritychain-report-{uuid}.pdf"
}
```

### Download Report
```
GET /api/download/{filename}
```
Downloads the specified PDF report.

## Configuration

### Environment Variables

Create a `.env` file in the `claritychain-backend` directory:

```bash
# Required: Your Anthropic API key
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### Application Settings

In `main.py`, you can adjust:

```python
MAX_FILES = 10                    # Maximum files per request
MAX_FILE_SIZE = 15 * 1024 * 1024  # 15MB in bytes
SUPPORTED_EXTENSIONS = {'pdf', 'docx', 'txt', 'csv', 'xlsx'}
```

In `summarizer.py`:

```python
model="claude-3-5-sonnet-20241022"  # Claude model
max_tokens=800                       # Response length
temperature=0.2                      # Response consistency
```

## Troubleshooting

### Backend won't start

**Issue**: `ANTHROPIC_API_KEY not configured`
- **Solution**: Make sure you created `.env` file with your API key

**Issue**: `ModuleNotFoundError`
- **Solution**: Run `pip install -r requirements.txt` in activated venv

### Summaries fail to generate

**Issue**: API errors or timeouts
- **Solution**: Check your API key is valid and has credits
- **Solution**: Try with smaller/fewer documents

**Issue**: "No text could be extracted"
- **Solution**: Ensure document isn't password-protected or corrupted
- **Solution**: Try converting to a different format

### Frontend can't connect to backend

**Issue**: CORS errors or connection refused
- **Solution**: Ensure backend is running on port 8000
- **Solution**: Check `API_BASE_URL` in index.html matches backend URL

## Development

### Adding New File Types

1. Add extraction function in `extractors.py`
2. Add extension to `SUPPORTED_EXTENSIONS` in `main.py`
3. Update file input accept attribute in `index.html`

### Customizing Summaries

Edit `SYSTEM_PROMPT` in `summarizer.py` to change the analysis focus.

### Changing PDF Styling

Modify styles in `pdf_generator.py` (colors, fonts, spacing).

## Security Best Practices

- ✅ Never commit `.env` files
- ✅ Use environment variables for secrets
- ✅ Keep API keys secure
- ✅ Update `.gitignore` to exclude sensitive files
- ✅ Rotate API keys if exposed
- ✅ Use HTTPS in production
- ✅ Implement rate limiting for production

## Production Deployment

For production use:

1. **Set specific CORS origins** in `main.py`:
   ```python
   allow_origins=["https://yourdomain.com"]
   ```

2. **Use proper web server**: Deploy with Gunicorn or similar
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

3. **Use environment-based config**: Separate dev/prod settings

4. **Add authentication**: Protect API endpoints

5. **Monitor API usage**: Track Anthropic API costs

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
- Check the troubleshooting section
- Review API documentation
- Verify all dependencies are installed correctly

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [Anthropic Claude](https://www.anthropic.com/)
- PDF generation with [ReportLab](https://www.reportlab.com/)
