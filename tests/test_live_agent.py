import os

import pytest

from agent.agent import Agent


@pytest.mark.skipif(
    not (
        os.getenv("ANTHROPIC_API_KEY")
        and os.getenv("AGENT_MODEL")
    ),
    reason="Anthropic API key or model is not configured",
)
def test_live_math_question():
    answer = Agent().run(
        "What is 12 * 12? Use the calculator."
    )

    assert "144" in answer
