# 04_rgb.py：RGB 調色盤：手機寫 R、G、B、Y、C、M、W、0、P（派對）或 #FF8000，RGB LED 就變色
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart, time

COLORS = {"R": (255, 0, 0), "G": (0, 255, 0), "B": (0, 0, 255),
          "Y": (255, 160, 0), "C": (0, 255, 255), "M": (255, 0, 255),
          "W": (255, 255, 255), "0": (0, 0, 0)}


def wheel(h):
    # 色相 0～359 → (r, g, b)：紅 → 綠 → 藍 → 紅，派對模式一直轉
    h %= 360
    x = h % 120 * 255 // 120
    if h < 120:
        return 255 - x, x, 0
    if h < 240:
        return 0, 255 - x, x
    return x, 0, 255 - x


ble_uart.start()
party = False
hue = 0
while True:
    msg = ble_uart.receive()
    if msg:
        cmd = msg.upper()
        if cmd in COLORS:
            party = False
            ble_uart.color(*COLORS[cmd])
            ble_uart.send("OK " + cmd)
            print("手機寫", cmd, "→", COLORS[cmd])
        elif len(cmd) == 7 and cmd[0] == "#":
            party = False
            r, g, b = int(cmd[1:3], 16), int(cmd[3:5], 16), int(cmd[5:7], 16)
            ble_uart.color(r, g, b)
            ble_uart.send("OK " + cmd)
            print("手機寫", cmd, "→", (r, g, b))
        elif cmd == "P":
            party = True
            ble_uart.send("PARTY!")
            print("派對模式：彩虹一直轉")
        else:
            ble_uart.send("? R G B Y C M W 0 P")
            print("看不懂：", msg)
    if party:
        hue += 6
        ble_uart.color(*wheel(hue))
    time.sleep_ms(30)
