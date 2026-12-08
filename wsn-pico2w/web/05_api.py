# 05_api.py：感測資料 API。瀏覽器打開 /api，拿到一串 JSON：距離、有沒有人、第幾次
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import web_cfg, sense, time

ap = web_cfg.start_ap()
s = web_cfg.open_server()
n = 0                                                    # 被問了幾次
t0 = time.time()


def read_now():
    # 這一刻的感測值，包成一個字典
    return {"group": web_cfg.GROUP,
            "id": myid.STUDENT,
            "dist": sense.distance_cm(),
            "pir": 1 if sense.someone() else 0,
            "n": n,
            "uptime": int(time.time() - t0),
            "clients": web_cfg.clients(ap)}


HOME = ("<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'></head>"
        "<body style='font-family:sans-serif;font-size:22px'><h1>G%02d 感測 API</h1>"
        "<p><a href='/api'>按這裡看 /api</a></p><p>看到一串 { } 就成功了，重新整理數字會變。</p></body></html>"
        % web_cfg.GROUP)

print("等手機來問…（按 Stop 結束）")
while True:
    r = web_cfg.get_request(s)                           # 沒人來就是 None，最多等 0.05 秒
    if r is None:
        continue
    conn, method, path, q, ip = r
    print(ip, method, path)
    if path == "/":
        web_cfg.reply(conn, HOME)
    elif path == "/api":
        n += 1
        data = read_now()
        web_cfg.reply_json(conn, data)                   # 回覆 JSON
        print("  回覆：", data)
    else:
        web_cfg.not_found(conn)
