GROUP = 99                       # ← 第 1 行：改成你們的組號（跟 ble_cfg.py 一樣）
# box.py：寶箱（第二片 Pico）：一直廣播 Box-Gxx；另存到第二片 Pico 時檔名改成 main.py，插上 USB 就自己開始
import bluetooth, time
from machine import Pin

name = "Box-G%02d" % GROUP       # 例如 Box-G05
ble = bluetooth.BLE()
ble.active(True)
adv = bytes((2, 0x01, 0x06, len(name) + 1, 0x09)) + name.encode()
ble.gap_advertise(100000, adv, connectable=False)       # 每 0.1 秒廣播一次
print("寶箱廣播中：", name)
led = Pin("LED", Pin.OUT)
while True:
    led.value(1)                 # 每秒閃一下：寶箱還活著
    time.sleep_ms(50)
    led.value(0)
    time.sleep_ms(950)
