# app/ai/__init__.py

# Minimal async function to make tests and imports work
async def generate_summary(text: str) -> str:
    # Just return a dummy summary for now
    return f"Summary of: {text}"
