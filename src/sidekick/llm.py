import ollama

from sidekick.db import Database
from sidekick.tools import Toolbox


class LLM:
    def __init__(self, model='gemma4', toolbox: Toolbox = None):
        self.model = model
        self.client = ollama.Client()
        self.toolbox = toolbox

    def ask(self, messages: list) -> str:
        response = self.client.chat(
            self.model, messages=messages, tools=self.toolbox.functions.values()
        )
        return response.message or ''


class Conversation:
    MAX_STEPS = 30
    MAX_MESSAGES = 30
    KEEP_RECENT = 10

    def __init__(
        self, llm: LLM, db: Database, toolbox: Toolbox, system: str = 'You are a helpful assistant!'
    ):
        self.system = system
        self.llm = llm
        self.db = db
        self.toolbox = toolbox
        self.messages = [{'role': 'system', 'content': self.system}]
        self.conversation_id = None
        self.is_new = True

    def add_message(self, prompt: str, role: str, tool_name: str = None, tool_calls: str = None):
        if not self.conversation_id:
            self.conversation_id = self.db.create_conversation()

        message = {'role': role, 'content': prompt}

        if tool_name:
            message['tool_name'] = tool_name
        if tool_calls:
            message['tool_calls'] = tool_calls

        self.messages.append(message)
        self.db.save_message(self.conversation_id, role, prompt, tool_calls, tool_name)

    def generate_title(self) -> None:
        request = {
            'role': 'user',
            'content': 'Write a title for this conversation in under 5 words. Reply with only the title, no formatting.',
        }

        try:
            title = self.llm.ask(self.messages + [request]).content.strip().strip('*"#').strip()
            if title:
                self.db.update_conversation_title(self.conversation_id, title[:80])
        except Exception as error:
            print(f'Could not create a title: {error}')

    def chat(self, prompt: str) -> str:
        self.add_message(prompt=prompt, role='user')

        response = self.llm.ask(self.messages)
        calls = [tool.model_dump() for tool in response.tool_calls or []]
        self.add_message(prompt=response.content or '', role='assistant', tool_calls=calls)

        steps = 0
        while response.tool_calls and steps < self.MAX_STEPS:
            steps += 1

            for tool in response.tool_calls:
                tool_name = tool.function.name
                args = tool.function.arguments
                result = self.toolbox.run(name=tool_name, args=args)
                self.add_message(role='tool', prompt=result, tool_name=tool_name)

            response = self.llm.ask(self.messages)
            calls = [tool.model_dump() for tool in response.tool_calls or []]
            self.add_message(role='assistant', prompt=response.content or '', tool_calls=calls)

        if self.is_new:
            self.generate_title()
            self.is_new = False

        if len(self.messages) > self.MAX_MESSAGES:
            self.compress_context()

        if response.tool_calls:
            return 'Stopped: too many steps.'

        return response.content or 'I got a blank reply. Please try again.'

    def compress_context(self):
        request = {
            'role': 'user',
            'content': 'Summarize our conversation so far. Keep names, facts and decisions.',
        }

        response = self.llm.ask(messages=self.messages + [request])

        system_prompt = self.messages[0]
        recent_prompts = self.messages[-self.KEEP_RECENT :]
        while recent_prompts and recent_prompts[0]['role'] != 'user':
            recent_prompts.pop(0)

        self.messages = [system_prompt] + [
            {
                'role': 'assistant',
                'content': f'Summary of our conversation so far:\n {response.content}',
            }
        ] + recent_prompts
