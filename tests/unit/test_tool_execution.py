from ai_cli.domain.entities.tool_call import ToolCall
from ai_cli.domain.ports.tool import Tool
from ai_cli.domain.use_cases.tool_execution import ToolExecutionUseCase


class MockTool(Tool):
    def __init__(self, name: str, result: str = "ok"):
        self._name = name
        self._result = result

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return "mock"

    def parameters(self) -> dict:
        return {"type": "object", "properties": {}}

    def execute(self, arguments: dict) -> str:
        return self._result


class FailingTool(Tool):
    @property
    def name(self) -> str:
        return "fail"

    @property
    def description(self) -> str:
        return "always fails"

    def parameters(self) -> dict:
        return {"type": "object", "properties": {}}

    def execute(self, arguments: dict) -> str:
        raise RuntimeError("intentional failure")


def test_execute_known_tool():
    uc = ToolExecutionUseCase(tools={"mock": MockTool("mock", "done")})
    tc = ToolCall(id="1", name="mock", arguments={})
    result = uc.execute(tc)
    assert result == "done"


def test_execute_unknown_tool():
    uc = ToolExecutionUseCase(tools={})
    tc = ToolCall(id="1", name="nonexistent", arguments={})
    result = uc.execute(tc)
    assert "unknown tool" in result.lower()


def test_execute_failing_tool():
    uc = ToolExecutionUseCase(tools={"fail": FailingTool()})
    tc = ToolCall(id="1", name="fail", arguments={})
    result = uc.execute(tc)
    assert "Error executing" in result
