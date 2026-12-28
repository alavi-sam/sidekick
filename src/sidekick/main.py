from sidekick.llm import LLM, Conversation
from sidekick.db import Database


def main():
    llm = LLM()
    db = Database()
    client = Conversation(llm, db)
    while True:
        prompt = input('>>')
        if prompt == 'exit()':
            break
        response = client.chat(prompt)
        print(response)

if __name__ == '__main__':
    main()

