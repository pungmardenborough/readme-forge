import tempfile
from pathlib import Path

from ai_cli.interface.tools.bash import BashTool
from ai_cli.interface.tools.edit_file import EditFileTool
from ai_cli.interface.tools.read_file import ReadFileTool
from ai_cli.interface.tools.registry import ToolRegistry
from ai_cli.interface.tools.search import SearchTool


def test_read_file():
    with tempfile.TemporaryDirectory() as tmp:
        tool = ReadFileTool(workspace=tmp)
        test_file = Path(tmp) / "test.txt"
        test_file.write_text("hello world", encoding="utf-8")

        result = tool.execute({"file_path": "test.txt"})
        assert "hello world" in result


def test_read_file_not_found():
    with tempfile.TemporaryDirectory() as tmp:
        tool = ReadFileTool(workspace=tmp)
        result = tool.execute({"file_path": "nope.txt"})
        assert "not found" in result.lower()


def test_read_file_outside_workspace():
    with tempfile.TemporaryDirectory() as tmp:
        tool = ReadFileTool(workspace=tmp)
        result = tool.execute({"file_path": "../outside.txt"})
        assert "outside workspace" in result.lower()


def test_edit_file():
    with tempfile.TemporaryDirectory() as tmp:
        tool = EditFileTool(workspace=tmp)
        result = tool.execute({"file_path": "new.txt", "content": "line1\nline2"})
        assert "written" in result.lower()
        content = (Path(tmp) / "new.txt").read_text(encoding="utf-8")
        assert content == "line1\nline2"


def test_edit_file_creates_dirs():
    with tempfile.TemporaryDirectory() as tmp:
        tool = EditFileTool(workspace=tmp)
        result = tool.execute({"file_path": "sub/dir/test.txt", "content": "deep"})
        assert "written" in result.lower()
        assert (Path(tmp) / "sub" / "dir" / "test.txt").exists()


def test_search_glob():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "a.py").write_text("")
        (Path(tmp) / "b.py").write_text("")
        tool = SearchTool(workspace=tmp)
        result = tool.execute({"pattern": "*.py", "mode": "glob"})
        assert "a.py" in result
        assert "b.py" in result


def test_search_grep():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "app.py").write_text("def hello():\n    pass\n")
        tool = SearchTool(workspace=tmp)
        result = tool.execute({"pattern": "def hello", "mode": "grep", "include": "*.py"})
        assert "app.py" in result
        assert "def hello" in result


def test_tool_registry():
    registry = ToolRegistry()
    assert registry.list_names() == []
    assert registry.to_llm_schema() == []

    registry.register(BashTool())
    assert registry.list_names() == ["bash"]
    schema = registry.to_llm_schema()
    assert len(schema) == 1
    assert schema[0]["function"]["name"] == "bash"
