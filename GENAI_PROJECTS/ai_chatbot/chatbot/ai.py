import os
from google import genai
from google.genai import types

INSTRUCTION = "You are a helpful assistant. Answer in simple English."


def get_reply(history):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return "Demo mode: add GEMINI_API_KEY in .env. You said: " + history[-1].text
    client = genai.Client(api_key=key)
    contents = [
        types.Content(role=m.role, parts=[types.Part(text=m.text)])
        for m in history
    ]
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=INSTRUCTION),
    )
    return response.text or "Sorry, I could not answer that."