# 05_morse.py：摩斯密碼機：手機寫一段英文或數字，Pico 用蜂鳴器和 RGB LED 打出摩斯密碼
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart, time

LETTERS = ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.."
DIGITS = "----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----."
MORSE = {}
for i, c in enumerate(LETTERS.split()):
    MORSE[chr(65 + i)] = c       # A～Z
for i, c in enumerate(DIGITS.split()):
    MORSE[str(i)] = c            # 0～9
DOT = 120                        # 一個「點」120 毫秒；「劃」是 3 個點那麼長


def play(text):
    for ch in text.upper():
        if ch == " ":
            time.sleep_ms(DOT * 4)                   # 字和字中間停 7 個點（前面已經停了 3 個）
            continue
        code = MORSE.get(ch)
        if not code:
            continue                                 # 摩斯密碼沒有的字就跳過
        print(ch, code)
        ble_uart.send(ch + " " + code)
        for s in code:
            ble_uart.buzzer.value(1)
            ble_uart.color(0, 120, 255)              # 響的時候亮藍光
            time.sleep_ms(DOT if s == "." else DOT * 3)
            ble_uart.buzzer.value(0)
            ble_uart.color(0, 0, 0)
            time.sleep_ms(DOT)                       # 點劃中間停 1 個點
        time.sleep_ms(DOT * 2)                       # 字母中間停 3 個點


ble_uart.start()
print("手機寫英文或數字（例如 SOS），Pico 會打成摩斯密碼")
while True:
    msg = ble_uart.receive()
    if msg:
        print("手機寫來：", msg)
        play(msg)
        ble_uart.send("DONE")
        print("打完了")
    time.sleep_ms(50)
