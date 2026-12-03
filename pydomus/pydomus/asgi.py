"""
ASGI config for pydomus project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pydomus.settings")

django_asgi_app = get_asgi_application()

from channels.auth import (
    AuthMiddlewareStack,  # For authentication in WebSocket connections
)
from channels.routing import (  # For routing different types of connections
    ProtocolTypeRouter,
    URLRouter,
)
from channels.security.websocket import (
    AllowedHostsOriginValidator,  # For security, to allow only certain hosts for WebSocket connections
)
from dashboard.routing import (
    websocket_urlpatterns,  # Import the WebSocket URL patterns from the dashboard app
)

application = ProtocolTypeRouter(
    {
        # For HTTP requests, use the default Django ASGI application
        "http": django_asgi_app,
        # WebSockets: checked, then sent to the consumers listed in routing.py
        "websocket": AllowedHostsOriginValidator(
            AuthMiddlewareStack(URLRouter(websocket_urlpatterns))
        ),
    }
)
