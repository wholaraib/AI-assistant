"""Tools the assistant can call. See NOTES.md for how to add one."""

from datetime import datetime


def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# Descriptions sent to the model
tools = [
    {
        "type": "function",
        "name": "get_current_time",
        "description": "Get the current date and time in the format YYYY-MM-DD HH:MM:SS",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
]

# Tool name -> Python function
available_tools_map = {
    "get_current_time": get_current_time,
}
