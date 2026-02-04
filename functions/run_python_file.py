import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file with arguments",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to retrieve file from, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of optional arguments for the python script to use in it's execution",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="An argument used in the python script execution"
                )
                
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if valid_target_dir is False:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if os.path.isfile(target_file) is False:
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if file_path.endswith(".py") is False:
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", file_path]
        if args is not None:
            command.extend(args)
        subprocess_results = subprocess.run(command, cwd=working_directory, capture_output=True, text=True, timeout=30)
        output = []
        if subprocess_results.returncode != 0:
            output.append(f"Process exited with code {subprocess_results.returncode}")
        if subprocess_results.stdout == "" and subprocess_results.stderr == "":
            output.append("No output produced")
        else:
            output.append(f"STDOUT: {subprocess_results.stdout}")
            output.append(f"STDERR: {subprocess_results.stderr}")
        
        return "\n".join(output)

    except Exception as e:
        return f"Error: executing Python file: {e}"
