import ntwrk as nk
import network
from machine import Pin
import time
import neopixel
import config
import random
import sys

class STATE: 
    HALT = 0
    BOOT = 1
    OK = 2
    OFFLINE = 3
    
STAT_NAMES = {
    network.STAT_IDLE: "IDLE",
    network.STAT_CONNECTING: "CONNECTING",
    network.STAT_GOT_IP: "GOT_IP",
    network.STAT_WRONG_PASSWORD: "WRONG_PASSWORD",
    network.STAT_NO_AP_FOUND: "NO_AP_FOUND",
    network.STAT_CONNECT_FAIL: "CONNECT_FAIL",
}

STYLE_STATE = {
    STATE.OK : ((0,255,165), [100]),
    STATE.HALT : ((255,0,0), [100]),
    STATE.OFFLINE: ((255,255,0), [100]),
    STATE.BOOT: ((80, 58, 242), [100]),
    network.STAT_CONNECTING: ((150, 0, 255), [500, 250])
}

def styles_brightness_adjust(brightness:float):
    for key in STYLE_STATE:
        color, pattern = STYLE_STATE[key]
        STYLE_STATE[key] = (tuple(map(lambda x: int(x*brightness), color)), pattern)

SYS_LED = neopixel.NeoPixel(Pin(config.SYS_LED_ID), 1)



SYS_STATE = STATE.BOOT
NETWORK_STATE = nk.wlan.status()

SYS_FLAGS = {
    "online" : False
}

def SET_SYS_STATE():
    global SYS_STATE
    if SYS_STATE == STATE.HALT: return
    if SYS_FLAGS["online"] == False: SYS_STATE = STATE.OFFLINE
    #elif SYS_FLAGS['another flag'] == False : SYS_STATE = STATE.another_state
    else: SYS_STATE = STATE.OK

_led_override = None
_led_time = 0
_led_state = 0
def UPDATE_LED():
    global _led_time, _led_state
    color,pattern = STYLE_STATE[SYS_STATE] if not _led_override else _led_override 
    if time.ticks_diff(time.ticks_ms(), _led_time) > pattern[_led_state-1]:
        SYS_LED[0] = color if _led_state%2==0 or len(pattern)==1 else (0,0,0)
        _led_state = (_led_state+1)%len(pattern)
        _led_time = time.ticks_ms()

    SYS_LED.write()

CONNECT_TIMEOUT_MS = 15000
_connect_started = None
_reconnect_delay=0
def NETWORK_MANAGE():
    global _led_override, _reconnect_delay, NETWORK_STATE, _connect_started

    SYS_FLAGS['online'] = nk.wlan.isconnected()
    NETWORK_STATE = nk.wlan.status()
    _led_override = None
    now = time.ticks_ms()

    if NETWORK_STATE == network.STAT_GOT_IP:
        _connect_started = None
        return

    if NETWORK_STATE == network.STAT_CONNECTING:
        if _connect_started is None:
            _connect_started = now
        if time.ticks_diff(now, _connect_started) > CONNECT_TIMEOUT_MS:
            # попытка зависла: сбрасываем и ждём RECONNECT_DELAY
            nk.wlan.disconnect()
            _connect_started = None
            _reconnect_delay = now
        else:
            _led_override = STYLE_STATE[network.STAT_CONNECTING]
        return
        
    _connect_started = None
    if time.ticks_diff(now, _reconnect_delay) > config.RECONNECT_DELAY * 1000:
        _reconnect_delay = now
        nk.connect()
        
dbg=0
_last = None
_last_err_anim = 0
if __name__ == "__main__":
    try:
        styles_brightness_adjust(config.SYS_LED_BRIGHTNESS)
        nk.wlan.active(True)
        UPDATE_LED()
        time.sleep_ms(1000)
        while(SYS_STATE != STATE.HALT):
            # if random.randint(0,200) < 50 and c>= 200: ## TODO: REMOVE LATER!
            #     v = 1/0
            NETWORK_MANAGE()
            SET_SYS_STATE()
            UPDATE_LED()
            # in loop:
            cur = (SYS_STATE, NETWORK_STATE)
            if cur != _last:
                print(f"SYS: {SYS_STATE}, NET: {STAT_NAMES.get(NETWORK_STATE, NETWORK_STATE)} {nk.wlan.config("ssid")}")
                _last = cur
            time.sleep_ms(50)
    except Exception as e :
        SYS_STATE = STATE.HALT
        sys.print_exception(e)
    print("HALTED!")
    while (SYS_STATE == STATE.HALT):
        if  time.ticks_diff(time.ticks_ms(),_last_err_anim) > 250:
            SYS_LED[0] = (0,0,0) if SYS_LED[0]!= (0,0,0) else STYLE_STATE[STATE.HALT][0]
            _last_err_anim = time.ticks_ms()
            SYS_LED.write()
        time.sleep_ms(50)

