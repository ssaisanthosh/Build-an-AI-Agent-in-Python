import os

from anthropic import Anthropic

from .tools import TOOL_SCHEMAS, run_tool


SYSTEM_PROMPT = (
    "You are a careful assistant. "
    "Use the calculator tool for mathematical calculations. "
    "Use get_current_time for questions about the current date or time. "
    "If you are unsure, say so instead of guessing."
)


class Agent:
    def __init__(
        self,
        client=None,
        max_steps: int = 8,
        model: str | None = None,
    ):
        self.model = model or os.getenv("AGENT_MODEL")

        if client is None:
            if not self.model:
                raise ValueError(
                    "Set AGENT_MODEL in your environment before "
                    "creating an Anthropic agent."
                )

            self.client = Anthropic()
        else:
            self.client = client
            self.model = self.model or "test-model"

        self.max_steps = max_steps
        self.messages = []

    def run(self, user_input: str) -> str:
        self.messages.append({
            "role": "user",
            "content": user_input,
        })

        for _ in range(self.max_steps):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOL_SCHEMAS,
                messages=self.messages,
            )

            self.messages.append({
                "role": "assistant",
                "content": response.content,
            })

            if response.stop_reason != "tool_use":
                return "".join(
                    block.text
                    for block in response.content
                    if block.type == "text"
                )

            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    output = run_tool(block.name, block.input)

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": output,
                    })

            self.messages.append({
                "role": "user",
                "content": tool_results,
            })

        return "I stopped because I reached the maximum number of steps."
