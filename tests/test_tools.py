from agent.tools import calculator, run_tool


def test_calculator_basic_math():
    assert calculator("2450 * 0.18") == "441.0"


def test_calculator_rejects_unsafe_input():
    result = calculator(
        "__import__('os').system('echo hi')"
    )

    assert result.startswith("Error")


def test_unknown_tool_returns_error_string():
    result = run_tool("does_not_exist", {})

    assert result.startswith("Error")
