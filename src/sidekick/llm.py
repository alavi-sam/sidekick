import ollama
from sidekick.db import Database
from sidekick.tools import Toolbox, check_datetime

toolbox = Toolbox([check_datetime])

class LLM:
    def __init__(self, model='gemma4'):
        self.model = model
        self.client = ollama.Client()

    def ask(self, messages: list) -> str:
        response = self.client.chat(self.model, messages=messages, tools=toolbox)
        return response.message.content or ''


class Conversation:
    MAX_MESSAGES = 10
    KEEP_RECENT = 4

    def __init__(self, llm: LLM, db: Database , toolbox: Toolbox, system: str = 'You are a helpful assistant!'):
        self.system = system
        self.llm = llm
        self.db = db
        self.toolbox = Toolbox
        self.messages = [
            {'role': 'system', 'content': self.system}
        ]
        self.conversation_id = None
        self.is_new = True

    def add_message(self, prompt: str, role: str):
        if not self.conversation_id:
            self.conversation_id = self.db.create_conversation()
        self.messages.append(
            {'role': role, 'content': prompt}
        )
        self.db.save_message(role=role, content=prompt, conversation_id=self.conversation_id)

    def generate_title(self) -> None:
        request = {
            'role': 'user',
            'content': 'Write a title for this conversation in under 5 words. Reply with only the title, no formatting.',
        }
        try:
            title = self.llm.ask(self.messages + [request]).strip().strip('*"#').strip()
            if title:
                self.db.update_conversation_title(self.conversation_id, title[:80])
        except Exception as error:
            print(f'Could not create a title: {error}')

    def chat(self, prompt: str) -> str:
        self.add_message(prompt=prompt, role='user')
        response = self.llm.ask(self.messages)
        self.add_message(prompt=response, role='assistant')
        if self.is_new:
            self.generate_title()
            self.is_new = False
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

