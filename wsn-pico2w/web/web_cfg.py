SSID = "你的手機熱點名稱"     # ← 第 1 行：手機熱點的名稱，照手機上顯示的抄（大小寫、空格、中文都要一樣）
PASSWORD = "你的熱點密碼"     # ← 第 2 行：手機熱點的密碼（練習 1 裝 OLED 驅動要上網，只用這一次）
GROUP = 99                   # ← 第 3 行：改成你們的組號，Pico 發出的 Wi-Fi 名稱和頻道都靠它
# 上面三行改好就好，下面不用動
AP_SSID = "PicoAP-G%02d" % GROUP          # Pico 自己發的 Wi-Fi 名稱，例如 PicoAP-G05
AP_PASSWORD = "wsnpico%02d" % GROUP       # 這個 Wi-Fi 的密碼，例如 wsnpico05
AP_CHANNEL = (1, 6, 11)[GROUP % 3]        # 各組分散在 1、6、11 三個不重疊的頻道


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


def start_ap():
    # Pico 自己當基地台：發出 PicoAP-Gxx，手機連上來，Pico 的地址固定是 192.168.4.1
    import network, time
    network.WLAN(network.STA_IF).active(False)    # 先關掉「去連別人」的模式
    ap = network.WLAN(network.AP_IF)
    ap.config(ssid=AP_SSID, key=AP_PASSWORD, channel=AP_CHANNEL)
    ap.active(True)
    for i in range(10):
        if ap.active():
            break
        time.sleep(0.5)
    ip = ap.ifconfig()[0]
    print("Wi-Fi 名稱：", AP_SSID)
    print("Wi-Fi 密碼：", AP_PASSWORD, "| 頻道：", AP_CHANNEL)
    print("手機連上這個 Wi-Fi 後，瀏覽器打開 http://" + ip)
    return ap


def clients(ap):
    # 現在有幾台手機連在 Pico 的 Wi-Fi 上（拿不到就回傳 -1）
    try:
        return len(ap.status("stations"))
    except Exception:
        return -1


def open_server(port=80):
    # 開一個網頁伺服器：在第 80 號門口等瀏覽器來敲門
    import socket
    addr = socket.getaddrinfo("0.0.0.0", port)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(3)
    s.settimeout(0.05)        # 最多等 0.05 秒：沒人來就先回去做別的事
    return s


def unquote(s):
    # 網址裡的 %E4%BD%A0、+ 換回原本的字
    s = s.replace("+", " ")
    out = bytearray()
    i = 0
    while i < len(s):
        if s[i] == "%" and i + 3 <= len(s):
            try:
                out.append(int(s[i + 1:i + 3], 16))
                i += 3
                continue
            except ValueError:
                pass
        out.extend(s[i].encode())
        i += 1
    try:
        return out.decode()
    except UnicodeError:
        return "?"


def parse_query(qs):
    # "t=HELLO&on=1" → {"t": "HELLO", "on": "1"}
    q = {}
    for part in qs.split("&"):
        if part:
            k, _, v = part.partition("=")
            q[unquote(k)] = unquote(v)
    return q


def get_request(s):
    # 有瀏覽器來敲門：回傳 (連線, 方法, 路徑, 參數, 對方 IP)；沒人就回傳 None
    try:
        conn, addr = s.accept()
    except OSError:
        return None
    conn.settimeout(1)
    try:
        first = conn.recv(1024).decode().split("\r\n")[0]   # 第一行：GET /api HTTP/1.1
        method, target, _ = first.split(" ", 2)
    except (OSError, ValueError, UnicodeError):
        conn.close()
        return None
    path, _, qs = target.partition("?")
    ip = addr[0] if isinstance(addr, tuple) else "?"
    return conn, method, path, parse_query(qs), ip


def send_all(conn, data):
    # 資料太長時 send 可能一次送不完，送到全部送出為止
    mv = memoryview(data)
    while mv:
        n = conn.send(mv)
        mv = mv[n:]


def reply(conn, body, ctype="text/html; charset=utf-8", code="200 OK"):
    # 回覆瀏覽器：先送「表頭」，空一行，再送內容，最後掛電話
    if isinstance(body, str):
        body = body.encode()
    head = ("HTTP/1.1 %s\r\nContent-Type: %s\r\nContent-Length: %d\r\n"
            "Cache-Control: no-store\r\nConnection: close\r\n\r\n") % (code, ctype, len(body))
    try:
        send_all(conn, head.encode() + body)
    except OSError:
        pass                  # 手機半路離開，就算了
    conn.close()


def reply_json(conn, data):
    import json
    reply(conn, json.dumps(data), "application/json")


def not_found(conn):
    reply(conn, "404 找不到這一頁", "text/plain; charset=utf-8", "404 Not Found")
