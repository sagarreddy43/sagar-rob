import os
import sys
import subprocess
import google.generativeai as genai
from dotenv import load_dotenv

def get_api_key():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable not set.")
        print("Please set it in your environment or create a .env file.")
        sys.exit(1)
    return api_key

def setup_gemini(api_key):
    genai.configure(api_key=api_key)
    # Using gemini-1.5-flash for speed and efficiency
    model = genai.GenerativeModel('gemini-1.5-flash')
    return model

def generate_command(model, user_prompt):
    system_prompt = """
    You are a Windows automation assistant. Your goal is to translate user natural language requests into executable PowerShell commands or Python code.
    
    Rules:
    1. If the request can be solved with a simple PowerShell command, return ONLY the PowerShell command.
    2. If the request is complex, return a Python script.
    3. Output format for PowerShell:
       POWERSHELL_COMMAND: <command>
    4. Output format for Python:
       PYTHON_SCRIPT:
       ```python
       <code_here>
       ```
    5. Do not include any explanations, markdown (except for python block), or conversational filler.
    6. Ensure commands are safe (read-only if possible, unless explicitly asked to modify).
    7. For file search, use 'Get-ChildItem'. ALWAYS add '-ErrorAction SilentlyContinue' when searching large directories or root drives to avoid permission errors.
    """
    
    response = model.generate_content(f"{system_prompt}\n\nUSER REQUEST: {user_prompt}")
    return response.text.strip()

def execute_powershell(command):
    print(f"\n[EXECUTING POWERSHELL]: {command}")
    try:
        # Using powershell.exe to execute the command
        result = subprocess.run(["powershell", "-Command", command], capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(f"[STDERR]: {result.stderr}")
    except Exception as e:
        print(f"Execution failed: {e}")

def execute_python_code(code):
    print(f"\n[EXECUTING PYTHON CODE]:\n{code}")
    try:
        exec(code, {'os': os, 'sys': sys, 'subprocess': subprocess})
    except Exception as e:
        print(f"Execution failed: {e}")

def main():
    load_dotenv()
    api_key = get_api_key()
    model = setup_gemini(api_key)
    
    print("🤖 Gemini Robot is ready! (Type 'exit' to quit)")
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ['exit', 'quit']:
                break
            if not user_input:
                continue
                
            print("Thinking...")
            response = generate_command(model, user_input)
            
            command_to_run = ""
            command_type = ""
            
            if response.startswith("POWERSHELL_COMMAND:"):
                command_to_run = response.replace("POWERSHELL_COMMAND:", "").strip()
                command_type = "powershell"
            elif "PYTHON_SCRIPT:" in response:
                # Extract code between ```python and ```
                try:
                    start = response.find("```python") + 9
                    end = response.find("```", start)
                    command_to_run = response[start:end].strip()
                    command_type = "python"
                except:
                    print(f"Could not parse python script. Raw response:\n{response}")
                    continue
            else:
                print(f"Unrecognized response format:\n{response}")
                continue
            
            print("-" * 40)
            if command_type == "powershell":
                print(f"Proposed Command: {command_to_run}")
            else:
                print(f"Proposed Python Code:\n{command_to_run}")
            print("-" * 40)
            
            confirm = input("Execute this? (y/n): ").lower()
            if confirm == 'y':
                if command_type == "powershell":
                    execute_powershell(command_to_run)
                else:
                    execute_python_code(command_to_run)
            else:
                print("Aborted.")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
