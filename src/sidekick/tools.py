from datetime import datetime, date
from sidekick.rag import create_embedding
from sidekick.db import Database
from sidekick.rag import insert_documents


class Toolbox:
    def __init__(self, functions: list):
        self.functions = {function.__name__: function for function in functions}

    def run(self, name: str, args: dict) -> str:
        try:
            return str(self.functions[name](**args))
        except Exception as error:
            return f'Error: {error!r}'


def check_datetime():
    """Get the current local date and time"""
    return datetime.now().strftime("%A %d %B %Y, %H:%M")


def days_until(day: str) -> str:
    """Count the days from today until a date. Always use this instead of counting yourself.

    Args:
        day: The date as YYYY-MM-DD, for example 2027-01-01.
    """
    days = (date.fromisoformat(day) - date.today()).days
    return f"{days} days from today"



def make_search_files(db: Database):
    def search_files(query: str) -> str:
        """Search all of Sam's files: notes, appointments, shopping lists, guides and manuals.

        Args:
            query: What to look for, as a short question.
        """
        insert_documents(db)
        embedding = create_embedding([query])[0]
        results = db.find_similar_docs(embedding, 4)

        return '\n\n'.join(f'Source: {source}\n{text}' for source, text, _ in results)

    return search_files
