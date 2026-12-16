# 03_notify.py：Pico 報數：每秒把「第幾次、晶片溫度」通知手機（TX），手指按住晶片看溫度變化
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart, time
from machine import ADC

sensor = ADC(4)                  # 第 4 號 ADC：Pico 晶片裡面的溫度感測器（不用接線）
ble_uart.start()
n = 0
while True:
    v = sensor.read_u16() * 3.3 / 65535          # 讀值換成電壓
    t = 27 - (v - 0.706) / 0.001721              # 電壓換成溫度（官方公式）
    n += 1
    msg = "n=%d T=%.1fC" % (n, t)
    if ble_uart.send(msg):                       # 有手機連著才送得出去
        print(msg, " → 已通知手機")
    else:
        print(msg, " （還沒有手機連）")
    ble_uart.led.toggle()                        # 每送一次，LED 換一次亮暗
    time.sleep(1)
