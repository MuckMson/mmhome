import network
from secrets import wifi
import time

wlan = network.WLAN(network.STA_IF)

import network
from secrets import wifi
import time

wlan = network.WLAN(network.STA_IF)

MIN_INTERVAL_MS = 5000   # минимум между попытками
_last_attempt = None

def connect():
    """Запускает ОДНУ попытку подключения и сразу возвращается."""
    global _last_attempt

    if not wlan.active():
        wlan.active(True)
        time.sleep_ms(300)          # дать драйверу стартовать

    if wlan.isconnected():
        return
    if wlan.status() == network.STAT_CONNECTING:
        return

    now = time.ticks_ms()
    if _last_attempt is not None and time.ticks_diff(now, _last_attempt) < MIN_INTERVAL_MS:
        return                       # слишком рано, статус мог ещё не обновиться
    _last_attempt = now

    try:
        wlan.disconnect()            # сбросить внутреннее состояние перед новой попыткой
    except OSError:
        pass
    wlan.connect(wifi["ssid"], wifi["password"])

def disconnect():
    wlan.disconnect()
    while wlan.status() != network.STAT_IDLE:
        time.sleep_ms(50)