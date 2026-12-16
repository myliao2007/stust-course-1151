# 07_hunt.py：熱冷尋寶：一直聽寶箱 Box-Gxx 的 RSSI，越近蜂鳴器嗶得越快、RGB 從藍變紅
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart, time

LEVELS = [(-50, "燙！就在旁邊", 120, (255, 0, 0)),    # RSSI 比 -50 大：最近
          (-65, "熱", 400, (255, 80, 0)),
          (-80, "溫", 1000, (255, 200, 0)),
          (-200, "冷", 2500, (0, 0, 255))]          # 其他：很遠

target = ble_cfg.BOX
print("尋寶：找", target)
last_beep = last_print = time.ticks_ms()
while True:
    rssi = ble_uart.rssi_of(target)              # 平均過的 RSSI；2 秒沒聽到是 None
    now = time.ticks_ms()
    if rssi is None:
        word, gap = "找不到寶箱", None
        ble_uart.color(0, 0, 0)
    else:
        for limit, word, gap, rgb in LEVELS:
            if rssi > limit:                     # 由近到遠一個一個比，第一個成立的就是
                break
        ble_uart.color(*rgb)
    if gap and time.ticks_diff(now, last_beep) >= gap:
        ble_uart.beep(40)                        # 嗶一聲
        last_beep = time.ticks_ms()
    if time.ticks_diff(now, last_print) >= 1000:
        shown = "沒聽到" if rssi is None else "%d dBm" % rssi
        print("%s：%s｜%s" % (target, shown, word))
        last_print = now
    time.sleep_ms(10)
