"""Read-only trace dashboard, including a fully offline HTML export."""

from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader, select_autoescape

from right_again.benchmark import EXPRESSIONS, folder, results, summarize
from right_again.core import CASES
from right_again.imports import SCOPE, inspect_imports
from right_again.storage import Store

templates = Environment(
    loader=FileSystemLoader(Path(__file__).parent), autoescape=select_autoescape(["html"])
)


def render(store, offline=False):
    project, setting = store.binding()
    lessons = []
    for case, spec in CASES.items():
        rule = store.head(case)
        decisions = store.history("decision", case, 8)
        attempts = store.history("lesson", case, 5)
        latest = decisions[0] if decisions else None
        lessons.append(
            {
                "case": case,
                "meta": spec,
                "rule": rule,
                "latest": latest,
                "attempts": attempts,
                "decisions": decisions,
                "expressions": EXPRESSIONS[case],
                "outcomes": store.history("outcome", case, 4),
            }
        )
    rows = results(folder(store) / "live")
    summary = summarize(rows)
    practice = store.home.name == "practice"
    calibration = store.head(SCOPE)
    return templates.get_template("index.html").render(
        calibration=calibration,
        delivery=inspect_imports(store) if calibration else None,
        lessons=lessons,
        project="snapshot" if offline else project[:8],
        setting=setting,
        offline=offline,
        events=store.history("event", limit=5),
        summary=summary,
        practice=practice,
        verified=sum(bool(x["rule"] and x["rule"]["status"] == "active") for x in lessons),
    )


def create_app(store):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/", response_class=HTMLResponse)
    def index():
        return HTMLResponse(
            render(store),
            headers={
                "Cache-Control": "no-store",
                "X-Frame-Options": "DENY",
                "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'",
            },
        )

    return app


def serve(store, port):
    store.binding()
    uvicorn.run(create_app(store), host="127.0.0.1", port=port)


def main():
    serve(Store(), 8765)
