import ollama

class LLM:
    def __init__(self, model='gemma4'):
        self.model = model
        self.client = ollama.Client()

    def ask(self, messages: list) -> str:
        response = self.client.chat(self.model, messages=messages)
        return response.message.content or ''


class Conversation:
    MAX_MESSAGES = 10
    KEEP_RECENT = 4

    def __init__(self, llm: LLM, system: str = 'You are a helpful assistant!'):
        self.system = system
        self.llm = llm
        self.messages = [
            {'role': 'system', 'content': self.system}
        ]

    def add_message(self, prompt: str, role: str):
        self.messages.append(
            {'role': role, 'content': prompt}
        )

    def chat(self, prompt: str) -> str:
        self.add_message(prompt=prompt, role='user')
        response = self.llm.ask(self.messages)
        self.add_message(prompt=response, role='assistant')
        if len(self.messages) > self.MAX_MESSAGES:
            self.compress_context()
        return response

    def compress_context(self):
        request = {
            'role': 'user',
            'content': 'Summarize our conversation so far. Keep names, facts and decisions.',
        }
        response = self.llm.ask(messages=self.messages + [request])
        system_prompt = self.messages[0]
        recent_prompts = self.messages[-self.KEEP_RECENT:]
        self.messages = [system_prompt] + [
            {
                'role': 'assistant',
                'content': f'Summary of our conversation so far:\n {response}'
            }
        ] + recent_prompts

