# 08_guard.py：挑戰。無人看守的警戒站：手機開「警戒」後，有人走過或東西太靠近，就嗶嗶叫、OLED 和網頁變紅、記下事件
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import web_cfg, sense, time

D_ALARM = 15                     # 比 15 公分近就算「太近」；測試時可以改
GRACE = 5                        # 按下「警戒：開」或「解除」後，給 5 秒離開，這段時間不叫

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G{G}</title>
<style>body{font-family:sans-serif;margin:0;background:#FFF8EF;color:#1E2233}
h1{margin:0;padding:14px 16px;background:#17A57E;color:#fff;font-size:24px}
body.alarm h1{background:#E53935}body.alarm{background:#FFE3E0}
.c{background:#fff;margin:12px;padding:14px;border-radius:14px;box-shadow:0 2px 6px #0002}
.t{color:#777;font-size:15px}.big{font-size:34px;font-weight:bold}
button{font-size:18px;padding:10px 16px;border:0;border-radius:10px;background:#1E2233;color:#fff;margin:4px 2px}
li{margin:4px 0}</style></head>
<body><h1 id="h">G{G} 警戒站</h1><p class="t" style="margin:8px 16px">組長 {ID}｜序號 {SN}</p>
<div class="c"><div class="t">狀態</div><div class="big" id="s">--</div>
<button onclick="go('/arm?on=1')">警戒：開</button><button onclick="go('/arm?on=0')">警戒：關</button>
<button onclick="go('/reset')">解除警報</button></div>
<div class="c"><div class="t">距離／人體紅外線（太近：{D} cm 以內）</div><div class="big"><span id="d">--</span>｜<span id="p">--</span></div></div>
<div class="c"><div class="t">事件紀錄（新的在上面）</div><ol id="e"></ol></div>
<script>
function $(i){return document.getElementById(i)}
async function go(u){try{await fetch(u,{cache:'no-store'})}catch(e){}tick1()}
async function tick1(){
 try{var r=await fetch('/api',{cache:'no-store'});var d=await r.json();
  document.body.className=d.alarm?'alarm':'';
  $('s').textContent=d.alarm?'警報！':(d.armed?'警戒中':'未警戒');
  $('d').textContent=d.dist==null?'--':d.dist.toFixed(1)+' cm';$('p').textContent=d.pir?'有人':'沒人';
  $('e').innerHTML=d.events.map(function(x){return '<li>'+x+'</li>'}).join('');}catch(e){$('s').textContent='連不上';}}
setInterval(tick1,1000);tick1();
</script></body></html>"""
PAGE = (PAGE.replace("{G}", "%02d" % web_cfg.GROUP).replace("{ID}", myid.STUDENT)
        .replace("{SN}", myid.SN).replace("{D}", str(D_ALARM)))

ap = web_cfg.start_ap()
s = web_cfg.open_server()
state = {"dist": None, "pir": 0, "armed": False, "alarm": False, "events": []}
why = ""                         # OLED 只會英文：警報原因的英文版
t0 = time.time()
quiet_until = 0                  # 在這個時間（秒）以前不發警報
last = time.ticks_ms()
last_toggle = time.ticks_ms()


def log(text):
    # 記一筆事件：「開機後 分:秒 發生什麼」，只留最新 6 筆
    sec = time.time() - t0
    line = "%02d:%02d %s" % (sec // 60, sec % 60, text)
    state["events"].insert(0, line)
    del state["events"][6:]
    print("事件：", line)


def check():
    # 警戒中：有人在動，或東西比 D_ALARM 近，就發警報（已經在叫就不重複記）
    global why
    d = state["dist"]
    reason = None
    if state["pir"]:
        reason, en = "有人走過", "PERSON"
    elif d is not None and d < D_ALARM:
        reason, en = "太近 %.1f cm" % d, "NEAR %.1f cm" % d
    if reason and state["armed"] and not state["alarm"]:
        if time.time() >= quiet_until:            # 剛按完按鈕的 5 秒內不算
            state["alarm"] = True
            why = en
            log("警報：" + reason)


def update():
    state["dist"] = sense.distance_cm()
    state["pir"] = 1 if sense.someone() else 0
    check()
    if state["alarm"]:
        sense.show(["!!! ALERT !!!", "", web_cfg.AP_SSID,
                    "", why, "", "reset on phone"])
    else:
        sense.show([web_cfg.AP_SSID, "192.168.4.1", "",
                    "ARMED" if state["armed"] else "not armed",
                    "D: " + sense.cm(state["dist"]),
                    "PIR: " + ("YES" if state["pir"] else "no")])


print("等手機來…（按 Stop 結束）")
while True:
    now = time.ticks_ms()
    if time.ticks_diff(now, last) >= 200:
        last = now
        update()
    if state["alarm"] and time.ticks_diff(now, last_toggle) >= 200:
        last_toggle = now
        sense.buzzer.value(1 - sense.buzzer.value())     # 警報：每 0.2 秒響、停、響、停
    elif not state["alarm"]:
        sense.buzzer.value(0)
    r = web_cfg.get_request(s)
    if r is None:
        continue
    conn, method, path, q, ip = r
    if path == "/":
        web_cfg.reply(conn, PAGE)
    elif path == "/api":
        web_cfg.reply_json(conn, state)
    elif path == "/arm":                                 # /arm?on=1 開警戒、/arm?on=0 關
        state["armed"] = q.get("on") == "1"
        state["alarm"] = False
        quiet_until = time.time() + GRACE
        log("警戒開" if state["armed"] else "警戒關")
        web_cfg.reply_json(conn, {"armed": state["armed"]})
    elif path == "/reset":                               # 解除警報，但繼續警戒
        state["alarm"] = False
        quiet_until = time.time() + GRACE
        log("解除警報")
        web_cfg.reply_json(conn, {"alarm": False})
    else:
        web_cfg.not_found(conn)
