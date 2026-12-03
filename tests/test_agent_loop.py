
from types import SimpleNamespace

from agent.agent import Agent


def text_block(text):
    return SimpleNamespace(
        type="text",
        text=text,
    )


def tool_block(tool_id, name, args):
    return SimpleNamespace(
        type="tool_use",
        id=tool_id,
        name=name,
        input=args,
    )


def response(blocks, stop_reason):
    return SimpleNamespace(
        content=blocks,
        stop_reason=stop_reason,
    )


class FakeClient:
    """Return predefined model responses for testing."""

    def __init__(self, scripted):
        self._scripted = list(scripted)
        self.messages = SimpleNamespace(
            create=self._create
        )

    def _create(self, **kwargs):
        return self._scripted.pop(0)


def test_agent_uses_tool_then_answers():
    client = FakeClient([
        response(
            [
                tool_block(
                    "t1",
                    "calculator",
                    {"expression": "2+2"},
                )
            ],
            "tool_use",
        ),
        response(
            [text_block("The answer is 4.")],
            "end_turn",
        ),
    ])

    agent = Agent(client=client)

    answer = agent.run("What is 2+2?")

    assert answer == "The answer is 4."

    # Check that the calculator result was sent back.
    tool_result_message = agent.messages[-1]

    assert tool_result_message["content"][0]["content"] == "4"


def test_agent_stops_at_step_limit():
    looping_response = response(
        [
            tool_block(
                "t1",
                "get_current_time",
                {},
            )
        ],
        "tool_use",
    )

    client = FakeClient([looping_response] * 3)

    agent = Agent(
        client=client,
        max_steps=3,
    )

    answer = agent.run("Keep calling tools")

    assert "maximum number of steps" in answer
