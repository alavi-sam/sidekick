from sidekick.llm import LLM, Conversation
from sidekick.db import Database
from sidekick.tools import Toolbox, check_datetime, list_notes, read_note, days_until


def main():
    SYSTEM = """You are Sidekick, Sam's personal assistant. Be brief.
    Sam's notes hold personal things like appointments, plans and shopping lists.
    If a question is about Sam, check the notes before saying you don't know."""
    toolbox = Toolbox([check_datetime, list_notes, read_note, days_until])
    llm = LLM(toolbox=toolbox)
    db = Database()
    client = Conversation(llm, db, toolbox, system=SYSTEM)

    while True:
        prompt = input('>>')
        if prompt == 'exit()':
            break

        response = client.chat(prompt)
        print(response)


if __name__ == '__main__':
    main()
