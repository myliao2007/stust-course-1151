# 06_radar.py：藍牙雷達：每 2 秒掃描一次，列出附近有名字的藍牙裝置，用 RSSI 排順序、畫長條
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart

print("藍牙雷達：找", ble_cfg.BOX, "和教室裡其他的 Pico")
n = 0
while True:
    found = ble_uart.scan(2000)                  # 掃 2 秒：{名字: RSSI}
    n += 1
    print("---- 第 %d 次掃描 ----" % n)
    print("有名字 %d 個、沒名字 %d 個" % (len(found), ble_uart.others()))
    rows = sorted(found.items(), key=lambda kv: kv[1], reverse=True)
    for name, rssi in rows[:8]:                  # 最強的 8 個
        bar = "#" * max(1, (rssi + 100) // 4)    # -100 dBm 一格起跳，每強 4 dB 多一格
        mark = "  <- 我們的寶箱" if name == ble_cfg.BOX else ""
        print("%-16s %4d dBm %s%s" % (name[:16], rssi, bar, mark))
