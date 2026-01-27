import openai
import asyncio

# just to make imports work
async def generate_summary(text: str) -> str:
    return f"Summary of: {text}"

