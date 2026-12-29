from sidekick.llm import LLM, Conversation
from sidekick.db import Database
from sidekick.rag import insert_documents
from sidekick.tools import Toolbox, check_datetime, days_until, make_search_files

SYSTEM = """You are Sidekick, Sam's personal assistant. Be brief.
Answer general knowledge questions directly.
For any other question, always use search_files first, even if you think you don't know.
If the results don't have the answer, say you couldn't find it. Never guess."""


def main():
    db = Database()
    insert_documents(db)

    toolbox = Toolbox([check_datetime, days_until, make_search_files(db)])
    llm = LLM(toolbox=toolbox)
    client = Conversation(llm, db, toolbox, system=SYSTEM)

    while True:
        prompt = input('>>')
        if prompt == 'exit()':
            break

        response = client.chat(prompt)
        print(response)


if __name__ == '__main__':
    main()
