# 07_remote.py：手機當遙控器。按「嗶一聲」蜂鳴器就響；打一句英文送到 OLED
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import web_cfg, sense, time

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G{G}</title>
<style>body{font-family:sans-serif;margin:0;background:#FFF8EF;color:#1E2233}
h1{margin:0;padding:14px 16px;background:#8B6BF2;color:#fff;font-size:24px}
.c{background:#fff;margin:12px;padding:14px;border-radius:14px;box-shadow:0 2px 6px #0002}
.t{color:#777;font-size:15px}.big{font-size:40px;font-weight:bold}
button{font-size:18px;padding:10px 16px;border:0;border-radius:10px;background:#1E2233;color:#fff;margin:4px 0}
input{font-size:18px;padding:8px;width:60%;border:1px solid #ccc;border-radius:8px}</style></head>
<body><h1>G{G} 手機遙控器</h1><p class="t" style="margin:8px 16px">組長 {ID}｜序號 {SN}</p>
<div class="c"><div class="t">距離／人體紅外線</div><div class="big"><span id="d">--</span>｜<span id="p">--</span></div></div>
<div class="c"><button onclick="go('/beep')">嗶一聲</button></div>
<div class="c"><div class="t">送一句英文到 OLED（最多 16 個字）</div>
<input id="m" maxlength="16" placeholder="HELLO G{G}"> <button onclick="go('/msg?t='+encodeURIComponent($('m').value))">送出</button>
<p class="t">OLED 現在顯示：<b id="o">--</b></p></div>
<div class="c"><div class="t">Pico 回覆</div><div id="r">--</div></div>
<script>
function $(i){return document.getElementById(i)}
async function go(u){var t=performance.now();
 try{var r=await fetch(u,{cache:'no-store'});var d=await r.json();
  $('r').textContent=JSON.stringify(d)+'（'+Math.round(performance.now()-t)+' ms）';}catch(e){$('r').textContent='沒有回應';}}
async function tick(){
 try{var r=await fetch('/api',{cache:'no-store'});var d=await r.json();
  $('d').textContent=d.dist==null?'--':d.dist.toFixed(1)+' cm';$('p').textContent=d.pir?'有人':'沒人';
  $('o').textContent=d.msg;}catch(e){}
 setTimeout(tick,1000);}
tick();
</script></body></html>"""
PAGE = PAGE.replace("{G}", "%02d" % web_cfg.GROUP).replace("{ID}", myid.STUDENT).replace("{SN}", myid.SN)

ap = web_cfg.start_ap()
s = web_cfg.open_server()
state = {"dist": None, "pir": 0, "msg": "HELLO", "beeps": 0}
last = time.ticks_ms()


def clean(t):
    # OLED 只會顯示英數字：中文和表情符號換成 ?，最多 16 個字
    out = ""
    for ch in t[:16]:
        out += ch if 32 <= ord(ch) < 127 else "?"
    return out


def update():
    state["dist"] = sense.distance_cm()
    state["pir"] = 1 if sense.someone() else 0
    sense.show([web_cfg.AP_SSID, "192.168.4.1", "",
                "D: " + sense.cm(state["dist"]),
                "PIR: " + ("YES" if state["pir"] else "no"),
                "", "MSG:", state["msg"]])


print("等手機來…（按 Stop 結束）")
while True:
    if time.ticks_diff(time.ticks_ms(), last) >= 200:
        last = time.ticks_ms()
        update()
    r = web_cfg.get_request(s)
    if r is None:
        continue
    conn, method, path, q, ip = r
    if path == "/":
        web_cfg.reply(conn, PAGE)
    elif path == "/api":
        web_cfg.reply_json(conn, state)
    elif path == "/beep":                                # 手機按「嗶一聲」
        sense.beep(200)
        state["beeps"] += 1
        print(ip, "要求嗶一聲，第", state["beeps"], "次")
        web_cfg.reply_json(conn, {"beeps": state["beeps"]})
    elif path == "/msg":                                 # 手機送來一句話：/msg?t=HELLO
        state["msg"] = clean(q.get("t", ""))
        print(ip, "要 OLED 顯示：", state["msg"])
        update()                                         # 馬上換字，不等下一輪
        web_cfg.reply_json(conn, {"msg": state["msg"]})
    else:
        web_cfg.not_found(conn)
