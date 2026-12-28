from datetime import datetime
from pathlib import Path

NOTES = Path('data/notes')


class Toolbox:
    def __init__(self, functions: list):
        self.functions = {
            function.__name__: function
            for function in functions
        }

    def run(self, name: str, args: dict) -> str:
        try:
            return str(self.functions[name](**args))
        except Exception as error:
            return f'Error: {error!r}'


def check_datetime():
    """Get the current local date and time"""
    return datetime.now().strftime("%A %d %B %Y, %H:%M")


def list_notes() -> str:
    """List the names of the user's note files."""
    return '\n'.join(file.name for file in NOTES.iterdir())

def read_note(filename: str) -> str:
    """Read one note. Use an exact file name from list_notes."""
    if filename not in [file.name for file in NOTES.iterdir()]:
        return 'Error: there is no note with that name.'
    return (NOTES / filename).read_text()