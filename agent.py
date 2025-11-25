import os
import json
from typing import Optional, List
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


read_file_definition = {
    "name": "read_file",
    "description": "Reads a file and returns its contents.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the file to read.",
            }
        },
        "required": ["file_path"],
    },
}
 
list_dir_definition = {
    "name": "list_dir",
    "description": "Lists the contents of a directory.",
    "parameters": {
        "type": "object",
        "properties": {
            "directory_path": {
                "type": "string",
                "description": "Path to the directory to list.",
            }
        },
        "required": ["directory_path"],
    },
}
 
write_file_definition = {
    "name": "write_file",
    "description": "Writes a file with the given contents.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the file to write.",
            },
            "contents": {
                "type": "string",
                "description": "Contents to write to the file.",
            },
        },
        "required": ["file_path", "contents"],
    },
}

delete_file_definition = {
    "name": "delete_file",
    "description": "Deletes a file.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the file to delete.",
            }
        },
        "required": ["file_path"],
    },
}
 
def read_file(file_path: str) -> dict:
    with open(file_path, "r") as f:
        return f.read()
 
def write_file(file_path: str, contents: str) -> bool:
    """Writes a file with the given contents."""
    with open(file_path, "w") as f:
        f.write(contents)
    return True
 
def list_dir(directory_path: str) -> list[str]:
    """Lists the contents of a directory."""
    full_path = os.path.expanduser(directory_path)
    return os.listdir(full_path)

def delete_file(file_path: str) -> bool:
    """Deletes a file."""
    os.remove(file_path)
    return True
 
file_tools = {
    "read_file": {"definition": read_file_definition, "function": read_file},
    "write_file": {"definition": write_file_definition, "function": write_file},
    "list_dir": {"definition": list_dir_definition, "function": list_dir},
    "delete_file": {"definition": delete_file_definition, "function": delete_file},
}


class Agent:
    def __init__(
        self, 
        model: str, 
        tools: Optional[List[dict]] = None, 
        system_instruction: Optional[str] = "You are a helpful assistant that can use the following tools to help the user.",
        approval_required: Optional[List[str]] = None
    ):
        self.model = model
        self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
        self.contents = []
        self.tools = tools or []
        self.system_instruction = system_instruction
        # Default actions that require human approval
        self.approval_required = approval_required or ["delete_file"]

    def run(self, contents: str):
        if isinstance(contents, list):
            self.contents.append({"role": "user", "parts": contents})
        else:
            self.contents.append({"role": "user", "parts": [{"text": contents}]})

        config = types.GenerateContentConfig(
            tools=[types.Tool(
                function_declarations=[
                    tool["definition"] for tool in self.tools.values()
                ])
            ],
        )
 
        response = self.client.models.generate_content(
            model=self.model, 
            contents=self.contents, 
            config=config
        )
        self.contents.append(response.candidates[0].content)

        if response.function_calls:
            functions_response_parts = []
            for function_call in response.function_calls:
                print(f"Function call: {function_call.name}")

                if function_call.name in self.tools:
                    # Human-in-the-loop for actions that need approval
                    if function_call.name in self.approval_required:
                        print(f"\n⚠️  WARNING: {function_call.name} is an action that needs approval!")
                        print(f"   Action: {function_call.name}")
                        print(f"   Arguments: {json.dumps(function_call.args, indent=2)}")
                        confirmation = input("   Do you want to proceed? (yes/no): ").strip().lower()
                        
                        if confirmation not in ['yes', 'y']:
                            result = {"error": f"Action {function_call.name} was cancelled by user"}
                            print(f"   ❌ Action cancelled by user")
                        else:
                            print(f"   ✅ Action confirmed, proceeding...")
                            result = {"result": self.tools[function_call.name]["function"](**function_call.args)}
                    else:
                        result = {"result": self.tools[function_call.name]["function"](**function_call.args)}
                else:
                    result = {"error": f"Function {function_call.name} not found"}
                
                print(f"result: {result}")
                functions_response_parts.append(
                    {
                        "functionResponse": {"name": function_call.name, "response": result}
                    }
                )

                return self.run(functions_response_parts)
 
        return response
    

agent = Agent(
    model="gemini-3-pro-preview", 
    tools=file_tools,
    system_instruction="You are a helpful assistant that can use the following tools to help the user."
)
# response1 = agent.run(
#     contents="list my files in the current directory?",
# )
# print(response1)
# print(response1.text)


# looping the agent
while True:
    user_input = input("User: ")
    if user_input.lower() == "quit":
        break

    response = agent.run(
        contents=user_input
    )
    print("Assistant: ", response.text)

