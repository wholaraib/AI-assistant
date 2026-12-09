# Learning notes

How this assistant works, for revising later.

## 1. LLMs have no memory

Each API call starts from zero: the model only sees what you send in that one request. Chat apps seem to remember because they send the **whole conversation every time**.

That's what `history` is: a list of every message so far, sent with each request.

```python
history = [{"role": "system", "content": "..."}]   # system prompt first
history.append({"role": "user", "content": "Hi"})
history.append({"role": "assistant", "content": "Hello!"})
```

| Role | Who |
|---|---|
| `system` | Instructions for the whole chat (personality, rules). Set in `.env` as `SYSTEM_PROMPT`. |
| `user` | You |
| `assistant` | The model's replies |

Limits: longer history = slower and more tokens. Every model has a maximum size (the **context window**). History disappears when the script stops unless you save it to a file.

## 2. The response object

`client.responses.create(...)` returns a `Response` object (`openai.types.responses.response.Response`), not plain text.

| Attribute | What it holds |
|---|---|
| `response.output` | List of items. Each has a `.type`: `"reasoning"`, `"message"` or `"function_call"` |
| `response.output_text` | Just the reply text |
| `response.model`, `.status`, `.usage` | Model name, `"completed"`, token counts |

`output_text` is a **property**: it loops through `output`, keeps `"message"` items, and joins their text. It's a safe shortcut for `response.output[1].content[0].text` (the position changes, so don't hard-code it).

See everything: `print(response.model_dump_json(indent=2))`

**Qwen3 thinks first.** The `"reasoning"` item is its thinking. It uses many tokens and makes replies slower. Add `/no_think` to the system prompt to turn it off.

## 3. Tool calling (function calling)

A model can only produce text. Tool calling lets it **ask your code to run a function**, then use the result.

```
You: What time is it?
 → request 1: model replies with a function_call (no text yet)
 → your code runs get_current_time() → "2026-12-09 14:32:10"
 → add the result to history
 → request 2: model replies "It's 2:32 PM!"
```

The model never runs anything. It only says *what* to run; your code runs it.

### Adding a new tool (all in `tools.py`)

1. **Write the function.**
2. **Describe it in `tools`.** This is all the model sees.
   - `name`: what the model uses to ask for it
   - `description`: how the model decides *when* to use it, so make it clear
   - `parameters`: inputs, as JSON Schema. Example with one input:
     ```python
     "parameters": {
         "type": "object",
         "properties": {
             "city": {"type": "string", "description": "City name, e.g. Lahore"}
         },
         "required": ["city"],
     }
     ```
3. **Add it to `available_tools_map`.** Map the name to the function itself (no parentheses).

### The tool loop, line by line

```python
while True:
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        break
    history += response.output
    for call in calls:
        history.append(run_tool(call))
    response = ask_model()
```

| Line | What it does |
|---|---|
| `calls = [... if item.type == "function_call"]` | List comprehension: keep only the tool requests from the output |
| `if not calls: break` | Empty list = no tools needed, so this is the final text answer |
| `history += response.output` | Save the model's request. It must see its own request next to the result. `+=` adds each item; `append` would add the list as one item. |
| `history.append(run_tool(call))` | Run the tool, add its result |
| `response = ask_model()` | Ask again with the results. The model may answer, or ask for another tool, so the loop repeats. |

### `run_tool(call)`

```python
args = json.loads(call.arguments or "{}")
result = available_tools_map[call.name](**args)
```

- `call.arguments` is JSON **text** like `'{"city": "Lahore"}'`. `json.loads` turns it into a dict. `or "{}"` handles empty input.
- `available_tools_map[call.name]` looks up the real function from the name text.
- `**args` unpacks the dict: `func(**{"city": "Lahore"})` → `func(city="Lahore")`.

The result is sent back as:

```python
{
    "type": "function_call_output",  # this is a tool result
    "call_id": call.call_id,         # which request it answers
    "output": str(result),           # must be text
}
```

`call_id` pairs each result with its request, which matters when the model calls several tools at once.

## 4. Debugging

Set `DEBUG = True` at the top of `simple_ai_assistant.py` to print `history` after tools run and after each answer. You'll see the `function_call` and `function_call_output` items appear.

## 5. Prompt frameworks

Checklists for writing good prompts, e.g. **Role, Context, Constraints, Task, Examples, Format**. Useful when writing `SYSTEM_PROMPT`.

## 6. Setup and git

- **venv**: a separate Python + packages for each project. `python3 -m venv .venv`, then `source .venv/bin/activate`.
- **`.gitignore`**: keeps `.env` (secrets), `.venv/` and `models/` (gigabytes) out of git.
- Don't commit model files. Write the model name in the README; anyone can `ollama pull` it.
- `git branch` shows nothing until the first commit.
