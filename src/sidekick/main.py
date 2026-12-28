from sidekick.llm import LLM, Conversation
from sidekick.db import Database
from sidekick.tools import Toolbox, check_datetime, list_notes, read_note

def main():
    toolbox = Toolbox([check_datetime, list_notes, read_note])
    llm = LLM(toolbox=toolbox)
    db = Database()
    client = Conversation(llm, db, toolbox)
    while True:
        prompt = input('>>')
        if prompt == 'exit()':
            break
        response = client.chat(prompt)
        print(response)

if __name__ == '__main__':
    main()

