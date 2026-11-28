"""Regression: literal empty routes and trailing slash identity."""

from graft_plus.graph import build_graph


def test_empty_and_multiline_routes_preserve_distinct_suffixes(tmp_path):
    (tmp_path / "api.py").write_text(
        'from fastapi import FastAPI, APIRouter\n'
        'app = FastAPI()\n'
        'router = APIRouter(prefix="/items")\n'
        '@router.get("")\n'
        'def index():\n'
        '    return None\n'
        '@router.get(\n'
        '    "/",\n'
        '    response_model=list[str],\n'
        ')\n'
        'def slash():\n'
        '    return []\n'
        'app.include_router(router, prefix="/v1")\n'
        'example = """\n'
        '@router.get("/fake")\n'
        'def fake():\n'
        '    pass\n'
        '"""\n',
        encoding="utf-8",
    )
    graph = build_graph(subject=tmp_path)
    nodes = {node["id"]: node for node in graph["nodes"]}
    assert "runtime-route:GET:/v1/items" in nodes
    assert "runtime-route:GET:/v1/items/" in nodes
    declarations = {
        node["path"]: node for node in nodes.values()
        if node["type"] == "http_route"
    }
    assert set(declarations) == {"", "/"}
    for suffix, handler in [("", "index"), ("/", "slash")]:
        assert any(
            edge["from"] == declarations[suffix]["id"]
            and edge["to"] == f"fn:api:{handler}"
            and edge["type"] == "handled_by"
            for edge in graph["edges"]
        )
