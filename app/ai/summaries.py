# app/ai/summaries.py
from typing import Optional
from openai import OpenAI
import logging

client = OpenAI(api_key="sk-your-api-key")

async def generate_summary(title: str, description: Optional[str]) -> str:
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You summarize production incidents for engineers. Be concise and actionable."
                },
                {
                    "role": "user",
                    "content": (
                        f"Title: {title}\n"
                        f"Description: {description or 'No description provided.'}"
                    )
                }
            ],
            max_tokens=120,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        logging.exception("AI summary generation failed")
        return "AI summary unavailable due to an error."
