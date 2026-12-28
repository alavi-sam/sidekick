from datetime import datetime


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
