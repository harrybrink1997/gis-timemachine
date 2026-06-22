from __future__ import annotations

from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from gis_timemachine import __version__
from gis_timemachine.paths import resource_path

templates = Jinja2Templates(directory=str(resource_path("templates")))


def render(request: Request, template_name: str, **context: object) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        template_name,
        {"version": __version__, **context},
    )
