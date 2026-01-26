import openai
import asyncio

async def generate_summary(title: str, description: str) -> str:
    """
    Generate a short summary for an incident using OpenAI API.
    """
    prompt = f"Summarize the following incident in 2-3 sentences:\n\nTitle: {title}\nDescription: {description}"

    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        lambda: openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=150
        )
    )
    summary = response['choices'][0]['message']['content'].strip()
    return summary
