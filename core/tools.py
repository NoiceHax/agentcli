"""
AI Agent CLI - Tool Definitions
Each tool is a function the agent can invoke during its reasoning loop.
"""

import os
import json
import subprocess
import webbrowser


def create_file(path: str, content: str) -> str:
    """Create or overwrite a file at the given path with the provided content."""
    try:
        dir_name = os.path.dirname(path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File created successfully: {path} ({len(content)} characters)"
    except Exception as e:
        return f"Error creating file: {str(e)}"


def read_file(path: str) -> str: 
    """Read and return the contents of a file."""
    try:
        if not os.path.exists(path):
            return f"Error: File '{path}' not found"
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        return content if content else "(empty file)"
    except Exception as e:
        return f"Error reading file: {str(e)}"


def list_files(directory: str = ".") -> str:
    """List all files in a directory recursively."""
    try:
        if not os.path.exists(directory):
            return f"Error: Directory '{directory}' not found"
        files = []
        skip_dirs = {".git", "node_modules", "__pycache__", ".next", ".venv", "venv"}
        for root, dirs, filenames in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for f in filenames:
                files.append(os.path.relpath(os.path.join(root, f), directory))
        return json.dumps(files, indent=2) if files else "No files found"
    except Exception as e:
        return f"Error listing files: {str(e)}"


def execute_command(cmd: str) -> str:
    """Execute a shell command and return the output."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=30
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += ("\n" if output else "") + result.stderr
        return output.strip() if output.strip() else "Command executed successfully (no output)"
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"


def open_browser(file_path: str) -> str:
    """Open a file in the default web browser."""
    try:
        abs_path = os.path.abspath(file_path)
        if not os.path.exists(abs_path):
            return f"Error: File '{abs_path}' not found"
        webbrowser.open(f"file:///{abs_path}")
        return f"Opened {abs_path} in browser"
    except Exception as e:
        return f"Error opening browser: {str(e)}"


# Registry mapping tool names to their functions
TOOL_REGISTRY = {
    "create_file": create_file,
    "read_file": read_file,
    "list_files": list_files,
    "execute_command": execute_command,
    "open_browser": open_browser,
}
