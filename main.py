from src.sidekick.llm import LLM, Conversation


if __name__ == '__main__':
    llm = LLM()
    client = Conversation(llm)
    while True:
        prompt = input('>>')
        if prompt == 'exit()':
            break
        response = client.chat(prompt)
        print(response)

