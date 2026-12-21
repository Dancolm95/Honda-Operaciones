"""P13.2 · Base y cookies independientes del piloto local."""

from .settings import *

DATABASES = {"default": {
    **DATABASES["default"],
    "NAME": BASE_DIR / "database" / "ensayo_p13" / "ensayo.sqlite3",
}}
SESSION_COOKIE_NAME = "ensayo_session"
CSRF_COOKIE_NAME = "ensayo_csrf"


def aviso_ensayo(request):
    return {"ensayo": True}


TEMPLATES = [{**TEMPLATES[0], "OPTIONS": {
    "context_processors": [
        *TEMPLATES[0]["OPTIONS"]["context_processors"],
        "honda_operacion.settings_ensayo.aviso_ensayo",
    ],
}}]
