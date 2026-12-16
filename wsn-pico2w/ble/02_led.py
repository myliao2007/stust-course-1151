# 02_led.py：手機開關燈：nRF Connect 連上 Pico，在 UART RX 寫 A 開燈、寫 B 關燈
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart, time

ble_uart.start()                 # 開 UART 服務、開始廣播
print("手機連", ble_cfg.NAME, "，UART RX 寫 A 開燈、B 關燈")
while True:
    msg = ble_uart.receive()     # 手機寫來的字；沒有就是 None
    if msg:
        print("手機寫來：", msg)
        if msg.upper() == "A":
            ble_uart.led.value(1)
            print("  → LED 亮")
        elif msg.upper() == "B":
            ble_uart.led.value(0)
            print("  → LED 暗")
        else:
            print("  → 看不懂，只認得 A、B")
    time.sleep_ms(50)
