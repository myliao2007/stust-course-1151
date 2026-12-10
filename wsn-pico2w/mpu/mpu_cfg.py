GROUP = 99                   # ← 第 1 行：改成你們的組號（練習 8 Pico 發的 Wi-Fi 名稱靠它）
DRY = 50000                  # ← 第 2 行：土壤溼度探棒放在空氣中的讀值（練習 2 自己量）
WET = 35000                  # ← 第 3 行：手握住探棒（白線以下）的讀值（練習 2 自己量）
# 上面三行改好就好，下面不用動（練習 8 才會用到）
AP_SSID = "PicoAP-G%02d" % GROUP          # Pico 自己發的 Wi-Fi 名稱，例如 PicoAP-G05
AP_PASSWORD = "wsnpico%02d" % GROUP       # 這個 Wi-Fi 的密碼，例如 wsnpico05
AP_CHANNEL = (1, 6, 11)[GROUP % 3]        # 各組分散在 1、6、11 三個不重疊的頻道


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


def open_server(port=80):
    # 開一個網頁伺服器：在第 80 號門口等瀏覽器來敲門
    import socket
    addr = socket.getaddrinfo("0.0.0.0", port)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(3)
    s.settimeout(0)           # 不等：沒人來就馬上回去量加速度（跌倒很快，不能漏掉）
    return s


def get_request(s):
    # 有瀏覽器來敲門：回傳 (連線, 路徑, 對方 IP)；沒人就回傳 None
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
    path = target.split("?")[0]
    ip = addr[0] if isinstance(addr, tuple) else "?"
    return conn, path, ip


def reply(conn, body, ctype="text/html; charset=utf-8", code="200 OK"):
    # 回覆瀏覽器：先送「表頭」，空一行，再送內容，最後掛電話
    if isinstance(body, str):
        body = body.encode()
    head = ("HTTP/1.1 %s\r\nContent-Type: %s\r\nContent-Length: %d\r\n"
            "Cache-Control: no-store\r\nConnection: close\r\n\r\n") % (code, ctype, len(body))
    try:
        data = memoryview(head.encode() + body)
        while data:
            n = conn.send(data)
            data = data[n:]
    except OSError:
        pass                  # 手機半路離開，就算了
    conn.close()


def reply_json(conn, data):
    import json
    reply(conn, json.dumps(data), "application/json")


def not_found(conn):
    reply(conn, "404 找不到這一頁", "text/plain; charset=utf-8", "404 Not Found")
