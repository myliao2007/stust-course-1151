# 08_fall_web.py：跌倒警報站：先「在掉」（接近 0 g）、馬上「撞到」（超過 1.8 g）就算跌倒；Pico 自己發 Wi-Fi，手機看儀表板、按「我沒事」解除
import myid
import mpu_cfg, node, time

FREE = 0.4                  # 合起來小於 0.4 g：正在往下掉
HIT = 1.8                   # 合起來大於 1.8 g：撞到了
WINDOW = 600                # 掉了之後 600 ms 內撞到，才算跌倒

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G{G}</title>
<style>body{font-family:sans-serif;margin:0;background:#FFF8EF;color:#1E2233}
h1{margin:0;padding:14px 16px;background:#17A57E;color:#fff;font-size:24px}
body.alarm h1{background:#E53935}body.alarm{background:#FFE3E0}
.c{background:#fff;margin:12px;padding:14px;border-radius:14px;box-shadow:0 2px 6px #0002}
.t{color:#777;font-size:15px}.big{font-size:30px;font-weight:bold;margin:4px 0}
#lv{position:relative;width:150px;height:150px;border-radius:50%;background:#EAF6F1;margin:8px auto;border:3px solid #17A57E}
#b{position:absolute;width:30px;height:30px;border-radius:50%;background:#FF6B5A;left:60px;top:60px}
button{font-size:20px;padding:10px 18px;border:0;border-radius:10px;background:#1E2233;color:#fff}
li{margin:4px 0}</style></head><body>
<h1>G{G} 跌倒警報站</h1><p class="t" style="margin:8px 16px">組長 {ID}</p>
<div class="c"><div class="t">狀態</div><div class="big" id="s">--</div><button onclick="ok()">我沒事</button></div>
<div class="c"><div class="t">傾斜：紅點像一顆球，往低的那邊滾</div><div id="lv"><div id="b"></div></div>
<div id="a" style="text-align:center">--</div></div>
<div class="c"><div class="t">溫度｜高度｜土壤溼度</div><div class="big" id="e">--</div></div>
<div class="c"><div class="t">事件（新的在上面）</div><ol id="ev"></ol></div>
<script>
function $(i){return document.getElementById(i)}
async function ok(){try{await fetch('/ok',{cache:'no-store'})}catch(e){}tick()}
async function tick(){try{var d=await(await fetch('/api',{cache:'no-store'})).json();
document.body.className=d.alarm?'alarm':'';
$('s').textContent=d.alarm?'跌倒了！':'正常（跌倒 '+d.falls+' 次）';
var x=Math.max(-60,Math.min(60,d.roll)),y=Math.max(-60,Math.min(60,d.pitch));
$('b').style.left=(60+x)+'px';$('b').style.top=(60+y)+'px';
$('a').textContent='前後 '+d.pitch+'°　左右 '+d.roll+'°　'+d.g+' g';
$('e').textContent=d.t+' °C｜'+d.h+' m｜'+d.soil+' %';
$('ev').innerHTML=d.events.map(function(x){return '<li>'+x+'</li>'}).join('')}
catch(e){$('s').textContent='連不上'}}
setInterval(tick,500);tick();
</script></body></html>"""
PAGE = PAGE.replace("{G}", "%02d" % mpu_cfg.GROUP).replace("{ID}", myid.STUDENT)

node.mpu_wake()
t, p0 = node.pressure(30)   # 開機的位置當高度 0
ap = mpu_cfg.start_ap()
s = mpu_cfg.open_server()
start = time.ticks_ms()
free_at = None              # 最後一次「在掉」是什麼時候
alarm = False
falls = 0
events = []


def clock():
    # 開機後過了幾分幾秒
    sec = time.ticks_diff(time.ticks_ms(), start) // 1000
    return "%02d:%02d" % (sec // 60, sec % 60)


def log(text):
    # 記一筆事件，只留最新 5 筆
    events.insert(0, clock() + " " + text)
    del events[5:]
    print("事件：", events[0])


def api(ax, ay, az, a):
    # 手機每 0.5 秒來問一次：把所有感測值包成 JSON
    pitch, roll = node.tilt(ax, ay, az)
    t, p = node.baro().read()
    return {"g": round(a, 2), "pitch": pitch, "roll": roll,
            "alarm": alarm, "falls": falls, "events": events,
            "t": round(t, 1), "h": round(node.height(p, p0), 2),
            "soil": node.soil_pct(node.soil_raw())}


log("開機")
while True:
    ax, ay, az = node.accel()
    a = node.mag(ax, ay, az)
    now = time.ticks_ms()
    if a < FREE:                                 # 第 1 步：在掉
        if free_at is None:
            print(clock(), "在掉… %.2f g" % a)
        free_at = now
    elif free_at is not None:
        if time.ticks_diff(now, free_at) > WINDOW:
            free_at = None                       # 掉完沒撞到：不算
        elif a > HIT:                            # 第 2 步：馬上撞到
            alarm = True
            falls += 1
            free_at = None
            log("跌倒！撞擊 %.1f g" % a)
    node.led.value(alarm and (now // 150) % 2)  # 跌倒了：LED 一直閃
    req = mpu_cfg.get_request(s)
    if req:
        conn, path, ip = req
        if path == "/":
            mpu_cfg.reply(conn, PAGE)
        elif path == "/api":
            mpu_cfg.reply_json(conn, api(ax, ay, az, a))
        elif path == "/ok":
            alarm = False
            log("我沒事（%s）" % ip)
            mpu_cfg.reply_json(conn, {"ok": 1})
        else:
            mpu_cfg.not_found(conn)
    time.sleep_ms(10)
