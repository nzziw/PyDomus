from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.template.loader import render_to_string

from .models import Device


def get_devices():
    """Devices with their last reading (used by home_view AND by read_sensor)."""
    devices = []
    for device in Device.objects.all():
        if device.device_type == Device.DeviceType.SWITCH:
            last_reading = device.switch_readings.first()
        else:
            last_reading = device.readings.first()
        devices.append({"device": device, "last_reading": last_reading})
    return devices


def notify_dashboard():
    """Send the updated device cards to every open dashboard."""
    html = render_to_string("dashboard/_sensors.html", {"devices": get_devices()})
    async_to_sync(get_channel_layer().group_send)(
        "sensors",
        {"type": "sensor.update", "html": html},
    )
