from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
history = []
system_prompt = os.getenv("SYSTEM_PROMPT")
history.append({"role": "system", "content": system_prompt})

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit", "bye"]:
        break
    message = {"role": "user", "content": user_input}
    history.append(message)
    response = client.responses.create(
        model=os.getenv("MODEL_NAME"),
        input=history
    )
    message = {"role": "assistant", "content": response.output_text}
    history.append(message)
    print("Assistant: " + response.output_text)
    