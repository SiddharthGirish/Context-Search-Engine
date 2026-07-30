import ollama
import traceback
import json
import re

# ------------------------ MODEL SETTINGS ------------------------
MODEL_ID = "qwen3:8b"

print(f"🔹 Initializing {MODEL_ID} using Ollama...")

# ------------------------ TEXT GENERATION FUNCTION ------------------------
def call_llm(prompt: str, max_tokens: int = 400):
    """
    Generate text using a locally running Ollama model.
    """

    try:
        # Trim very long prompts
        if len(prompt) > 3800:
            prompt = prompt[:3800] + "..."

        response = ollama.chat(
            model=MODEL_ID,
            think=False,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert academic assistant. "
                        "Always follow the user's instructions exactly. "
                        "When JSON is requested, return ONLY valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.3,
                "num_predict": max_tokens
            }
        )

        print("=" * 80)
        print(response)
        print("=" * 80)

        text = response["message"]["content"].strip()

        print("=" * 80)
        print(text)
        print("=" * 80)

        # ---------------- CLEANUP ----------------

        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

        text = re.sub(r'(\r|\n)+\s*("summary")', r' \2', text)

        # Auto close braces
        if text.count("{") > text.count("}"):
            text += "}" * (text.count("{") - text.count("}"))

        if text.count("[") > text.count("]"):
            text += "]" * (text.count("[") - text.count("]"))

        preview = text[:200].replace("\n", " ")
        print(f"🔍 Model output preview: {preview}")

        return text

    except Exception as e:
        traceback.print_exc()
        return f"Error generating text: {e}"