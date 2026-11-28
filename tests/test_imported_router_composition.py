"""Source-backed composition through imported router modules."""

from graft_plus.graph import build_graph


def test_imported_router_modules_and_factories_compose(tmp_path):
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "items.py").write_text(
        "from fastapi import APIRouter\n"
        "router = APIRouter(prefix='/items')\n"
        "@router.get('')\n"
        "def index():\n"
        "    return []\n"
    )
    (pkg / "factory.py").write_text(
        "from fastapi import APIRouter\n"
        "def make():\n"
        "    router = APIRouter(prefix='/factory')\n"
        "    @router.get('/status')\n"
        "    def status():\n"
        "        return True\n"
        "    return router\n"
    )
    (pkg / "main.py").write_text(
        "from fastapi import FastAPI\n"
        "from pkg import (\n"
        "    items as item_module,\n"
        "    factory,\n"
        ")\n"
        "from . import items as relative_items\n"
        "import pkg.items as direct_items\n"
        "from missing import items as unknown\n"
        "app = FastAPI(\n"
        "    title='example',\n"
        ")\n"
        "app.include_router(\n"
        "    item_module.router,\n"
        "    prefix='/v1',\n"
        ")\n"
        "app.include_router(relative_items.router, prefix='/relative')\n"
        "app.include_router(direct_items.router, prefix='/direct')\n"
        "app.include_router(factory.make(), prefix='/v2')\n"
        "app.include_router(unknown.router, prefix='/unknown')\n"
        "app.include_router(item_module.router, prefix=DYNAMIC_PREFIX)\n"
    )
    graph = build_graph(subject=tmp_path)
    paths = {
        node["path"] for node in graph["nodes"]
        if node["type"] == "runtime_route"
    }
    assert paths == {
        "/v1/items", "/relative/items", "/direct/items", "/v2/factory/status",
    }
