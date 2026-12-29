"""Protected, read-only delivery of the approved static demo.

The full preview has its own deployment and requires the verified private
index. This app contains no academic retrieval or provider routes.
"""
from pathlib import Path
import os
import re
from secrets import compare_digest
from urllib.parse import urlsplit

import modal

app = modal.App("registerguard-catalog")
origin = "https://kalzyr61--registerguard-catalog.us-east.modal.run"
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("fastapi==0.168.4")
    .add_local_dir(str(Path(__file__).resolve().parents[1] / "frontend/dist"), remote_path="/public")
)


def static_preview(directory, users):
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.security import HTTPBasic
    from starlette.responses import PlainTextResponse, RedirectResponse
    from starlette.staticfiles import StaticFiles

    if not isinstance(users, dict) or not users or any(
        not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name)
        or not isinstance(pw, str) or not pw.isascii() or len(pw) < 20
        for name, pw in users.items()
    ):
        raise ValueError("Individual preview credentials are required")
    if not (directory / "index.html").is_file():
        raise RuntimeError("Missing public build")
    web = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    credentials = HTTPBasic(auto_error=False)

    @web.middleware("http")
    async def protect(request: Request, call_next):
        # A link from another site has no Origin on a top-level document GET.
        # Keep the exception confined to navigation, never API calls or embeds.
        headers = request.headers
        navigation = (
            request.method == "GET" and request.url.path in {"/", "/Register-Guard", "/Register-Guard/"}
            and "origin" not in headers and headers.get("sec-fetch-mode") == "navigate"
            and headers.get("sec-fetch-dest") == "document"
        )
        if (headers.getlist("host") != [urlsplit(origin).netloc]
                or headers.getlist("origin") not in ([], [origin])
                or (headers.get("sec-fetch-site") == "cross-site" and not navigation)):
            return PlainTextResponse("Invalid origin", status_code=403)
        try:
            supplied = await credentials(request)
        except HTTPException:
            supplied = None
        if not (supplied and supplied.username in users and compare_digest(
            supplied.password.encode(), users[supplied.username].encode()
        )):
            return PlainTextResponse("Preview authentication required", status_code=401,
                                     headers={"WWW-Authenticate": 'Basic realm="RegisterGuard catalog"'})
        if request.method not in ("GET", "HEAD"):
            return PlainTextResponse("Read-only preview", status_code=405)
        if request.url.path == "/Register-Guard":
            return RedirectResponse("/Register-Guard/")
        response = await call_next(request)
        response.headers.update({"Cache-Control": "private, no-store", "X-Frame-Options": "DENY",
                                 "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"})
        return response

    @web.get("/")
    async def home():
        return RedirectResponse("/Register-Guard/")

    web.mount("/Register-Guard", StaticFiles(directory=directory, html=True))
    return web


@app.function(
    image=image, cpu=(1, 1), memory=(3072, 3072), gpu=None,
    min_containers=0, max_containers=1, scaledown_window=20, timeout=30,
    secrets=[modal.Secret.from_name("registerguard-catalog-access-v2", required_keys=["RG_PREVIEW_USERS_JSON"])],
    include_source=True,
)
@modal.concurrent(max_inputs=4)
@modal.asgi_app(label="registerguard-catalog")
def serve():
    import json

    return static_preview(Path("/public"), json.loads(os.environ["RG_PREVIEW_USERS_JSON"]))
