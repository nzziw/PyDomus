from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer


class SensorConsumer(WebsocketConsumer):
    group = "sensors"  # same name as in notify_dashboard()

    def connect(self):
        # Called when the browser opens the WebSocket (ws-connect)
        if not self.scope["user"].is_authenticated:
            return self.close()
        # Register this connection in the "sensors" group, in Redis
        async_to_sync(self.channel_layer.group_add)(self.group, self.channel_name)
        self.accept()

    def disconnect(self, code):
        # Called when the tab is closed: remove this connection from the group
        async_to_sync(self.channel_layer.group_discard)(self.group, self.channel_name)

    def sensor_update(self, event):
        # Called by group_send with "type": "sensor.update"
        self.send(text_data=event["html"])  # send the HTML to this browser
