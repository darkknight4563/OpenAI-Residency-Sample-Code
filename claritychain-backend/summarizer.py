"""
Document summarization using Anthropic's Claude API.
Focuses on procurement and vendor analysis.
"""

import os
from typing import List
from anthropic import Anthropic


# Procurement-focused system prompt
SYSTEM_PROMPT = """You are an expert procurement analyst. Your task is to analyze vendor documents and extract key information relevant to procurement decisions.

Focus on identifying and summarizing:
- Vendor capabilities and service offerings
- Pricing structures and cost information
- Compliance and certifications
- Delivery terms and timelines
- Key contract terms and conditions
- Risk factors and limitations
- Competitive advantages or differentiators

Provide a concise, structured summary that helps procurement teams make informed decisions. Use bullet points for clarity."""


def get_anthropic_client() -> Anthropic:
    """
    Initialize and return Anthropic client.

    Returns:
        Anthropic client instance

    Raises:
        ValueError: If API key is not configured
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

    return Anthropic(api_key=api_key)


def summarize_text(text: str, filename: str = "document") -> str:
    """
    Summarize a single text using Claude API.

    Args:
        text: The text to summarize
        filename: Name of the source file (for context)

    Returns:
        Summary text
    """
    client = get_anthropic_client()

    user_prompt = f"""Analyze and summarize the following vendor document: {filename}

Document content:
{text}

Provide a procurement-focused summary."""

    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=800,
            temperature=0.2,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )

        return response.content[0].text

    except Exception as e:
        raise ValueError(f"Error calling Claude API: {str(e)}")


def summarize_chunks(chunks: List[str], filename: str = "document") -> str:
    """
    Summarize multiple chunks and combine them.

    Args:
        chunks: List of text chunks
        filename: Name of the source file

    Returns:
        Combined summary
    """
    if len(chunks) == 1:
        return summarize_text(chunks[0], filename)

    # Summarize each chunk
    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        chunk_name = f"{filename} (part {i+1}/{len(chunks)})"
        summary = summarize_text(chunk, chunk_name)
        chunk_summaries.append(summary)

    # If we have multiple chunk summaries, combine them
    if len(chunk_summaries) > 1:
        client = get_anthropic_client()
        combined_prompt = f"""The following are summaries of different sections of the vendor document "{filename}".
Please create a unified, coherent summary that combines these sections:

{chr(10).join([f"Section {i+1}:{chr(10)}{summary}{chr(10)}" for i, summary in enumerate(chunk_summaries)])}

Provide a consolidated procurement-focused summary."""

        try:
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                temperature=0.2,
                system=SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": combined_prompt
                    }
                ]
            )

            return response.content[0].text

        except Exception as e:
            # If combination fails, return individual summaries
            return "\n\n".join([f"Part {i+1}:\n{s}" for i, s in enumerate(chunk_summaries)])

    return chunk_summaries[0]
