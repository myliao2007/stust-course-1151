# 04_hello_web.py：Pico 自己發 Wi-Fi，當一個最小的網站；手機瀏覽器打開就看到你們組的名牌
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import web_cfg, socket

ap = web_cfg.start_ap()                                  # 發出 PicoAP-Gxx，地址 192.168.4.1

addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]          # 網頁固定走第 80 號門口
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(3)
print("網頁伺服器開好了，等手機來…")

n = 0
while True:
    conn, who = s.accept()                               # 停在這裡，等瀏覽器來敲門
    conn.settimeout(2)                                   # 敲了門卻不講話，最多等 2 秒
    try:
        req = conn.recv(1024).decode()                   # 讀瀏覽器送來的「請求」
    except OSError:
        conn.close()
        continue
    first = req.split("\r\n")[0]                         # 第一行像 GET / HTTP/1.1
    print(who[0], "→", first)
    if first.startswith("GET / "):
        n += 1
        body = ("<html><head><meta charset='utf-8'>"
                "<meta name='viewport' content='width=device-width'></head>"
                "<body style='font-family:sans-serif;font-size:22px'>"
                "<h1>G%02d 的 Pico 2 W</h1>"
                "<p>組長學號：%s</p><p>板子序號：%s</p>"
                "<p>你是第 %d 位訪客</p></body></html>"
                % (web_cfg.GROUP, myid.STUDENT, myid.SN, n))
        head = "HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n"
    else:
        body = "404 找不到這一頁"                          # 例如瀏覽器自己要的 /favicon.ico
        head = "HTTP/1.1 404 Not Found\r\nContent-Type: text/plain; charset=utf-8\r\nConnection: close\r\n\r\n"
    conn.send((head + body).encode())                    # 回覆：表頭、空一行、內容
    conn.close()                                         # 講完就掛電話
