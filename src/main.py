import ntwrk as nk
import network
from machine import Pin
import time
import neopixel
import config

class STATE: 
    HALT = 0
    BOOT = 1
    OK = 2
    OFFLINE = 3
    
STYLE_STATE = {
    STATE.OK : ((0,255,165), [100]),
    STATE.HALT : ((255,0,0), [100]),
    STATE.OFFLINE: ((255,255,255), [100]),
    STATE.BOOT: ((80, 58, 242), [100]),
    network.STAT_CONNECTING: ((245, 179, 66), [100])
}

SYS_LED = neopixel.NeoPixel(Pin(48), 1)

SYS_STATE = STATE.BOOT
NETWORK_STATE = nk.wlan.status()

SYS_FLAGS = {
    "online" : False
}

def SET_SYS_STATE():
    global SYS_STATE
    if SYS_FLAGS["online"] == False: SYS_STATE = STATE.OFFLINE
    #elif SYS_FLAGS['another flag'] == False : SYS_STATE = STATE.another_state
    else: SYS_STATE = STATE.OK

_led_override = None
_led_override_time = time.ticks_ms()
def UPDATE_LED():
    if _led_override:
        SYS_LED[0] = _led_override[0]
    else:
        SYS_LED[0] = STYLE_STATE[SYS_STATE][0]
    SYS_LED.write()

_isconnecting = False
_reconnect_delay = 0
def NETWORK_MANAGE():
    global _led_override, _isconnecting, _led_override_time, _reconnect_delay
    
    SYS_FLAGS['online'] = nk.wlan.isconnected()
    NETWORK_STATE = nk.wlan.status()
    ovrd = time.ticks_diff(time.ticks_ms(), _led_override_time)
    if ovrd >= 2000: _led_override_time = time.ticks_ms()
    if NETWORK_STATE == network.STAT_IDLE:
        nk.connect()
    elif NETWORK_STATE == network.STAT_CONNECTING:
        _isconnecting = False
        _led_override = STYLE_STATE[NETWORK_STATE] if ovrd < 2000 else None
    elif NETWORK_STATE == network.STAT_GOT_IP:
        _isconnecting = False
        _led_override = None
    elif NETWORK_STATE == network.STAT_WRONG_PASSWORD:
        _led_override = None
        _isconnecting = False 
    else: 
        _isconnecting = False
        _led_override = None
        if time.ticks_diff(time.ticks_ms(), _reconnect_delay) > config.RECONNECT_DELAY*1000:
            nk.connect()
        
        

if __name__ == "__main__": 
    nk.wlan.active(True)
    while(True):
        NETWORK_MANAGE()
        
        SET_SYS_STATE()
        UPDATE_LED()
        time.sleep_ms(50)