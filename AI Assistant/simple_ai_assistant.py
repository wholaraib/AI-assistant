"""Simple AI assistant with tool calling. See NOTES.md for how it works."""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tools import available_tools_map, tools

DEBUG = False  # True prints the history at each step

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
history = [{"role": "system", "content": os.getenv("SYSTEM_PROMPT")}]


def ask_model():
    return client.responses.create(model=MODEL_NAME, input=history, tools=tools)


def debug(label):
    if DEBUG:
        print(f"\n--- {label} ---\n{history}\n")


def run_tool(call):
    args = json.loads(call.arguments or "{}")
    result = available_tools_map[call.name](**args)
    return {
        "type": "function_call_output",
        "call_id": call.call_id,
        "output": str(result),
    }


while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit", "bye"]:
        break

    history.append({"role": "user", "content": user_input})
    response = ask_model()

    # Keep running tools until the model replies with text
    while True:
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            break

        history += response.output
        for call in calls:
            history.append(run_tool(call))
        debug("after running tools")

        response = ask_model()

    history.append({"role": "assistant", "content": response.output_text})
    debug("after final answer")
    print(f"Assistant: {response.output_text}")
