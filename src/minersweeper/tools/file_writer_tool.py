from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import os


class FileWriterToolInput(BaseModel):
    """Input schema for FileWriterTool."""
    file_path: str = Field(..., description="The path where the file should be saved")
    content: str = Field(..., description="The content to write to the file")


class FileWriterTool(BaseTool):
    name: str = "File Writer Tool"
    description: str = (
        "Writes content to a specified file path. Use this to save generated code or other content to files."
    )
    args_schema: Type[BaseModel] = FileWriterToolInput

    def _run(self, file_path: str, content: str) -> str:
        """Write content to the specified file path."""
        try:
            # Create directory if it doesn't exist
            directory = os.path.dirname(file_path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            
            # Write content to file
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)
            
            return f"Successfully wrote content to {file_path}"
        except Exception as e:
            return f"Error writing to file {file_path}: {str(e)}"