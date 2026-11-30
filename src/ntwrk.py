import network
from secrets import wifi
import time

wlan = network.WLAN(network.STA_IF)

def connect():
    """Запускает ОДНУ попытку подключения и сразу возвращается."""
    if not wlan.active():
        wlan.active(True)
    if wlan.isconnected():
        return
    if wlan.status() == network.STAT_CONNECTING:
        return  # попытка уже идёт, второй connect() вызывать нельзя
    wlan.connect(wifi["ssid"], wifi["password"])


def reconnect(): return connect()