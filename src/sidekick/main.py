from sidekick.llm import LLM, Conversation
from sidekick.db import Database
from sidekick.tools import Toolbox, check_datetime

def main():
    llm = LLM()
    db = Database()
    toolbox = Toolbox([check_datetime])
    client = Conversation(llm, db, toolbox)
    while True:
        prompt = input('>>')
        if prompt == 'exit()':
            break
        response = client.chat(prompt)
        print(response)

if __name__ == '__main__':
    main()

