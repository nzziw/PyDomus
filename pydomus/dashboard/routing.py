from django.urls import path

from .consumers import SensorConsumer

websocket_urlpatterns = [
    path("ws/sensors/", SensorConsumer.as_asgi()),
]
