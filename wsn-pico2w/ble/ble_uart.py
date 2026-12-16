# ble_uart.py：藍牙小工具（照 MicroPython 官方 bluetooth 範例改寫）：廣播、手機連線收發文字、掃描附近的藍牙
import bluetooth, time
from micropython import const
from machine import Pin, PWM
import ble_cfg

_IRQ_CENTRAL_CONNECT = const(1)       # 手機連上了
_IRQ_CENTRAL_DISCONNECT = const(2)    # 手機斷線了
_IRQ_GATTS_WRITE = const(3)           # 手機寫了東西過來
_IRQ_SCAN_RESULT = const(5)           # 掃描：聽到一個廣播
_IRQ_SCAN_DONE = const(6)             # 掃描：時間到了

# Nordic UART Service（NUS）：nRF Connect 有時寫出 UART RX／TX 的名字，有時只顯示號碼：6E400002＝RX、6E400003＝TX
UART_UUID = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
RX_UUID = bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E")    # RX：手機 → Pico（手機寫）
TX_UUID = bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E")    # TX：Pico → 手機（Pico 通知）
_WRITE_NR, _WRITE, _NOTIFY = const(0x04), const(0x08), const(0x10)
# UART 服務：TX 給 Pico 通知手機，RX 給手機寫
UART_SERVICE = (UART_UUID, ((TX_UUID, _NOTIFY), (RX_UUID, _WRITE | _WRITE_NR)))

ble = bluetooth.BLE()
ble.active(True)
led = Pin("LED", Pin.OUT, value=0)              # 板子上的小 LED（綠色，在 USB 旁邊）
buzzer = Pin(ble_cfg.BUZZER, Pin.OUT, value=0)  # 有源蜂鳴器：1 響、0 停
rgb = [PWM(Pin(p), freq=1000) for p in ble_cfg.RGB]

conn = None          # 現在連著的手機（None：沒有人連）
inbox = []           # 手機寫過來、還沒處理的訊息
tx = rx = None       # TX、RX 兩個 characteristic 的代號（start() 之後才有）
my_name = ble_cfg.NAME
seen = {}            # 掃描結果：{名字: 最強的 RSSI}
everyone = set()     # 掃描到的所有裝置（用位址分）
named = set()        # 其中有名字的
scanning = [False]
track = {"name": None, "rssi": None, "at": 0}


def color(r, g, b):
    # RGB LED：每個顏色 0～255（0 是暗、255 最亮）
    for p, v in zip(rgb, (r, g, b)):
        p.duty_u16(v * 257)


color(0, 0, 0)       # 一開始 RGB 先關掉


def beep(ms=60):
    buzzer.value(1)
    time.sleep_ms(ms)
    buzzer.value(0)


def adv_payload(name):
    # 廣播封包：旗標 [2, 0x01, 0x06]＋名字 [長度, 0x09, 名字…]，整包最多 31 bytes
    return bytes((2, 0x01, 0x06, len(name) + 1, 0x09)) + name.encode()


def decode_name(adv):
    # 從廣播封包裡找出名字（類型 0x09 完整名字、0x08 簡短名字）；沒有就回傳 None
    i = 0
    while i + 1 < len(adv):
        n = adv[i]
        if n == 0:
            break
        if adv[i + 1] in (0x08, 0x09):
            try:
                return bytes(adv[i + 2:i + 1 + n]).decode()
            except UnicodeError:
                return None
        i += 1 + n
    return None


def _irq(event, data):
    # 藍牙事件都從這裡進來：連線、斷線、手機寫入、掃描結果
    global conn
    if event == _IRQ_CENTRAL_CONNECT:
        conn = data[0]
        print("[手機連上了]")
    elif event == _IRQ_CENTRAL_DISCONNECT:
        conn = None
        print("[手機斷線了，重新廣播]")
        try:
            advertise()
        except OSError:
            pass                      # 程式被停掉時藍牙已經關了，就不用再廣播
    elif event == _IRQ_GATTS_WRITE:
        msg = ble.gatts_read(rx).decode().strip()
        if msg:
            inbox.append(msg)
    elif event == _IRQ_SCAN_RESULT:
        addr_type, addr, adv_type, rssi, adv = data
        a = bytes(addr)
        everyone.add(a)
        name = decode_name(adv)
        if name:
            named.add(a)
            if name not in seen or rssi > seen[name]:
                seen[name] = rssi
            if name == track["name"]:
                old = track["rssi"]
                track["rssi"] = rssi if old is None else round(old * 0.6 + rssi * 0.4)   # 平均一下，比較不會跳
                track["at"] = time.ticks_ms()
    elif event == _IRQ_SCAN_DONE:
        scanning[0] = False


ble.irq(_irq)


def advertise(name=None):
    # 開始廣播：每 0.1 秒喊一次名字；掃描回應（resp）附上 UART 服務的號碼
    global my_name
    if name:
        my_name = name
    resp = bytes((17, 0x07)) + bytes(UART_UUID)
    ble.gap_advertise(100000, adv_data=adv_payload(my_name), resp_data=resp)


def start(name=None):
    # 開一個 UART 服務（RX 讓手機寫、TX 通知手機），然後開始廣播等手機來連
    global tx, rx
    ble.config(gap_name=name or my_name)
    ((tx, rx),) = ble.gatts_register_services((UART_SERVICE,))
    ble.gatts_set_buffer(rx, 100, True)     # 手機一次最多可以寫 100 個字元
    advertise(name)
    print("藍牙名稱：", my_name, "｜等手機來連…")


def connected():
    return conn is not None


def receive():
    # 拿出手機寫來的下一則訊息；沒有就回傳 None
    return inbox.pop(0) if inbox else None


def send(text):
    # 通知手機（TX）：每包最多 20 bytes，太長就切開送；沒人連就回傳 False
    if conn is None:
        return False
    data = text.encode()
    try:
        for i in range(0, len(data), 20):
            ble.gatts_notify(conn, tx, data[i:i + 20])
    except OSError:
        return False
    return True


def scan(ms=2000):
    # 掃描 ms 毫秒：回傳 {名字: 最強的 RSSI}；沒名字的數量看 others()
    seen.clear()
    everyone.clear()
    named.clear()
    scanning[0] = True
    ble.gap_scan(ms, 30000, 30000, True)    # 掃 ms 毫秒，一直聽、主動問名字
    time.sleep_ms(ms + 100)                 # 等掃描結束（聽到的都已經記進 seen）
    return seen


def others():
    return len(everyone) - len(named)


def rssi_of(name, ms=2000):
    # 追蹤一個名字：背景一直掃描，回傳平均過的 RSSI；超過 ms 毫秒沒聽到就回傳 None
    if track["name"] != name:
        track["name"], track["rssi"] = name, None
    if not scanning[0]:
        scanning[0] = True
        ble.gap_scan(1000, 30000, 30000, True)
    if track["rssi"] is None or time.ticks_diff(time.ticks_ms(), track["at"]) > ms:
        track["rssi"] = None
        return None
    return track["rssi"]
