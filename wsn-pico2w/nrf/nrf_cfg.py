SSID = "你的手機熱點名稱"     # ← 第 1 行：手機熱點的名稱，照手機上顯示的抄（只有練習 1 裝驅動要上網）
PASSWORD = "你的熱點密碼"     # ← 第 2 行：手機熱點的密碼
GROUP = 99                   # ← 第 3 行：改成你們的組號，配對、頻道、地址都靠它
DRY = 50000                  # ← 第 4 行：土壤溼度探棒放在空氣中的讀值（練習 2 自己量）
WET = 20000                  # ← 第 5 行：土壤溼度探棒插進水裡的讀值（練習 2 自己量）
# 上面五行改好就好，下面不用動
import struct
PAIR = (GROUP + 1) // 2                          # 第 1、2 組是第 1 對，第 3、4 組是第 2 對…
PARTNER = GROUP + 1 if GROUP % 2 else GROUP - 1  # 隔壁那一組：單數組配下一組，雙數組配上一組
CHANNEL = 76 + (PAIR - 1) % 8                    # 每一對一個頻道：76～83（2476～2483 MHz，避開 Wi-Fi）
ADDR = ("WSN%02d" % PAIR).encode()               # 這一對的地址（5 個位元組），例如 b"WSN03"
SIZE = 32                                        # 每個封包固定 32 個位元組（nRF24L01+ 最多就是 32）

# 封包格式（27 個位元組，不滿 32 的部分自動補 0）
FMT = "<BBH8sBhIhhhH"   # 組號、種類、序號、組長學號、土壤%、溫度×100、氣壓 Pa、高度 cm、前後傾、左右傾、震動 mg
HELLO, DATA, ALARM = 0, 1, 2
KIND = {HELLO: "打招呼", DATA: "定時", ALARM: "警報"}


def connect_hotspot():
    # 連上手機熱點（只有練習 1 要上網裝驅動時用）
    import network, time
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("連線到", SSID, "…")
        wlan.connect(SSID, PASSWORD)
        for i in range(20):
            if wlan.isconnected() or wlan.status() < 0:
                break
            time.sleep(1)
    if not wlan.isconnected():
        raise RuntimeError("連不上熱點，status = %d" % wlan.status())
    print("熱點連上了，IP：", wlan.ifconfig()[0])
    return wlan


def show_pair():
    # 印出這一組的配對資訊：兩組印出來的頻道、地址要一樣
    print("第 %d 組｜第 %d 對（夥伴是第 %d 組）｜頻道 %d（%d MHz）｜地址 %s"
          % (GROUP, PAIR, PARTNER, CHANNEL, 2400 + CHANNEL, ADDR.decode()))


def radio(power=3):
    # 建立 nRF24L01+：SPI0（SCK GP18、MOSI GP19、MISO GP16）、CSN GP17、CE GP20
    # power：0 最小（-18 dBm）… 3 最大（0 dBm）；速度固定 250 kbps（最遠）
    from machine import Pin, SPI
    import nrf24l01
    spi = SPI(0, sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    try:
        nrf = nrf24l01.NRF24L01(spi, Pin(17), Pin(20), channel=CHANNEL, payload_size=SIZE)
    except OSError:
        raise OSError("nRF24L01+ 沒有回應：檢查線 16～22，VCC 要接 3V3")
    levels = (nrf24l01.POWER_0, nrf24l01.POWER_1, nrf24l01.POWER_2, nrf24l01.POWER_3)
    nrf.set_power_speed(levels[power], nrf24l01.SPEED_250K)
    return nrf


def send(nrf, data):
    # 送一個封包：對方回 ACK（收到確認）就回傳重送了幾次（0～8），8 次都沒回就回傳 -1
    try:
        nrf.send(data)
    except OSError:
        nrf.flush_tx()            # 沒送到的那筆清掉，下一筆才不會又把舊的送一次
        return -1
    return nrf.reg_read(0x08) & 0x0F    # OBSERVE_TX 暫存器的低 4 位元：剛剛那筆重送了幾次


def pack(kind, seq, student, soil=0, t=0.0, pa=0, h=0.0,
         pitch=0, roll=0, shake=0.0):
    # 把感測值包成位元組：小數先乘 100 變整數，單位見 FMT 的說明
    soil = max(0, min(100, int(soil)))            # 土壤 0～100 %
    mg = min(65535, int(shake * 1000))            # 震動：g 換成 mg
    sid = student.encode()[:8]                    # 學號：字串換成位元組，最多 8 個
    return struct.pack(FMT, GROUP, kind, seq & 0xFFFF, sid, soil,
                       int(t * 100), int(pa), int(h * 100),
                       int(pitch), int(roll), mg)


def unpack(buf):
    # 把收到的 32 個位元組拆回一個字典
    (g, kind, seq, sid, soil, t, pa,
     h, pitch, roll, mg) = struct.unpack_from(FMT, buf)
    return {"group": g, "kind": kind, "seq": seq,
            "id": sid.rstrip(b"\x00").decode(), "soil": soil,
            "t": t / 100, "pa": pa, "h": h / 100,
            "pitch": pitch, "roll": roll, "shake": mg / 1000}
