"""
PDF report generation for vendor summaries.
Uses ReportLab for creating formatted PDF documents.
"""

import os
import uuid
from datetime import datetime
from typing import List, Dict
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib import colors


def generate_pdf_report_custom(summaries: List[Dict[str, str]], filename: str = None) -> str:
    """
    Generate a PDF report from vendor summaries.

    Args:
        summaries: List of dictionaries containing 'filename' and 'summary' keys
        filename: Optional custom filename (without extension)

    Returns:
        Generated PDF filename

    Raises:
        ValueError: If report generation fails
    """
    try:
        # Generate unique filename if not provided
        if filename is None:
            filename = f"claritychain-report-{uuid.uuid4()}"

        # Ensure filename doesn't have extension
        if filename.endswith('.pdf'):
            filename = filename[:-4]

        # Create reports directory if it doesn't exist
        reports_dir = os.path.join(os.path.dirname(__file__), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        # Full path for the PDF
        pdf_path = os.path.join(reports_dir, f"{filename}.pdf")

        # Create the PDF document
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )

        # Container for the 'Flowable' objects
        elements = []

        # Define styles
        styles = getSampleStyleSheet()

        # Custom title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )

        # Custom heading style
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#16213e'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )

        # Custom body style
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            textColor=colors.HexColor('#0f3460'),
            spaceAfter=12,
            alignment=TA_LEFT,
            leading=16
        )

        # Metadata style
        meta_style = ParagraphStyle(
            'MetaStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontStyle='italic'
        )

        # Add title
        title = Paragraph("Vendor Summary Report", title_style)
        elements.append(title)

        # Add metadata
        report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        metadata = Paragraph(f"Generated on {report_date}", meta_style)
        elements.append(metadata)

        # Add summary count
        summary_count = Paragraph(
            f"Total Documents Analyzed: {len(summaries)}",
            meta_style
        )
        elements.append(summary_count)
        elements.append(Spacer(1, 0.3*inch))

        # Add each summary
        for i, summary_data in enumerate(summaries, 1):
            # Add vendor document heading
            vendor_heading = Paragraph(
                f"{i}. {summary_data['filename']}",
                heading_style
            )
            elements.append(vendor_heading)

            # Add summary content
            # Replace newlines with <br/> tags for proper formatting
            summary_text = summary_data['summary'].replace('\n', '<br/>')
            summary_para = Paragraph(summary_text, body_style)
            elements.append(summary_para)

            # Add spacing between summaries
            elements.append(Spacer(1, 0.3*inch))

            # Add page break after each summary except the last one
            if i < len(summaries):
                elements.append(PageBreak())

        # Build the PDF
        doc.build(elements)

        return f"{filename}.pdf"

    except Exception as e:
        raise ValueError(f"Error generating PDF report: {str(e)}")


def get_report_path(filename: str) -> str:
    """
    Get the full path for a report file.

    Args:
        filename: Name of the report file

    Returns:
        Full path to the report file
    """
    reports_dir = os.path.join(os.path.dirname(__file__), "reports")
    return os.path.join(reports_dir, filename)
