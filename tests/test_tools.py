from app.tools.base import Source, Tool, ToolRegistry, ToolResult
from app.tools.search import make_web_search_tool


def echo_tool(name="echo"):
    return Tool(
        name=name,
        description="Echo text back.",
        parameters={"text": "text to echo"},
        func=lambda text: ToolResult(text),
    )


def test_register_and_call():
    reg = ToolRegistry([echo_tool()])
    assert reg.call("echo", {"text": "hi"}).text == "hi"
    assert reg.names() == ["echo"]


def test_duplicate_registration_rejected():
    reg = ToolRegistry([echo_tool()])
    try:
        reg.register(echo_tool())
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_unknown_tool_is_error_result():
    res = ToolRegistry([echo_tool()]).call("nope", {})
    assert res.is_error
    assert "echo" in res.text  # lists the tools that do exist


def test_bad_arguments_are_error_result():
    res = ToolRegistry([echo_tool()]).call("echo", {"wrong": 1})
    assert res.is_error
    assert "Bad arguments" in res.text


def test_exception_inside_tool_is_error_result():
    def boom():
        raise RuntimeError("kaput")

    reg = ToolRegistry([Tool("boom", "d", {}, boom)])
    res = reg.call("boom", {})
    assert res.is_error and "kaput" in res.text


def test_subset_is_an_allowlist_and_ignores_missing_names():
    reg = ToolRegistry([echo_tool("a"), echo_tool("b")])
    sub = reg.subset(["a", "not_installed"])
    assert sub.names() == ["a"]
    assert sub.call("b", {"text": "x"}).is_error


def test_describe_lists_tools_and_arguments():
    text = ToolRegistry([echo_tool()]).describe()
    assert "echo(text)" in text and "text to echo" in text
    assert "no tools" in ToolRegistry().describe()


def test_web_search_returns_sources():
    rows = [
        {"title": "UPI report", "href": "https://a.example/upi", "body": "UPI grew fast."},
        {"title": "Rural banking", "href": "https://b.example/rural", "body": "Agents help."},
    ]
    tool = make_web_search_tool(search_fn=lambda q, n: rows)
    res = ToolRegistry([tool]).call("web_search", {"query": "upi"})
    assert not res.is_error
    assert [s.url for s in res.sources] == ["https://a.example/upi", "https://b.example/rural"]
    assert res.sources[0].content == "UPI grew fast."


def test_web_search_skips_rows_without_url():
    tool = make_web_search_tool(search_fn=lambda q, n: [{"title": "x", "body": "y"}])
    res = ToolRegistry([tool]).call("web_search", {"query": "q"})
    assert res.sources == []
    assert "No results" in res.text


def test_web_search_handles_empty_query_and_failure():
    def broken(q, n):
        raise ConnectionError("offline")

    reg = ToolRegistry([make_web_search_tool(search_fn=broken)])
    assert reg.call("web_search", {"query": "  "}).is_error
    failed = reg.call("web_search", {"query": "x"})
    assert failed.is_error and "offline" in failed.text


def test_web_search_passes_max_results():
    seen = {}

    def spy(q, n):
        seen["n"] = n
        return []

    ToolRegistry([make_web_search_tool(search_fn=spy, max_results=3)]).call("web_search", {"query": "x"})
    assert seen["n"] == 3