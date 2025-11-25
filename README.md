# Gemini Agent

A simple agent implementation using Google's Gemini API that can interact with the file system through function calling. The agent includes a human-in-the-loop mechanism for actions that need a human in the loop like file deletion, requiring user confirmation before execution.

## Features

- File operations: read, write, list directories, and delete files
- Human-in-the-loop confirmation for actions that need approval (e.g., `delete_file`)
- Interactive command-line interface
- Extensible tool system

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
```bash
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file with your Google API key:
```bash
GOOGLE_API_KEY=your_api_key_here
```

## Usage

Run the agent:
```bash
python agent.py
```

Then interact with the agent through the command line. Type `quit` to exit.

## Example

```
(venv) victorbarra@Victors-Laptop test-gemini % python agent.py

User: create a new file with hello world in it
Function call: write_file
result: {'result': True}
Assistant:  I have created a new file named `hello.txt` with the content "hello world".

User: now delete that file 
Function call: delete_file

⚠️  WARNING: delete_file is a sensitive action!
   Action: delete_file
   Arguments: {
  "file_path": "hello.txt"
}
   Do you want to proceed? (yes/no): yes
   ✅ Action confirmed, proceeding...
result: {'result': True}
Assistant:  I have deleted the file `hello.txt`.

User: quit
(venv) victorbarra@Victors-Laptop test-gemini % 
```

## Customization

You can customize which actions require human confirmation by passing a `approval_required` list when creating the agent:

```python
agent = Agent(
    model="gemini-3-pro-preview", 
    tools=file_tools,
    approval_required=["delete_file", "write_file"]  # Add more as needed
)
```

