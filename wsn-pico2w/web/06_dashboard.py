# 06_dashboard.py：手機上的即時儀表板。網頁每秒問一次 /api，自己更新距離、有沒有人，還會算連線品質
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import web_cfg, sense, time

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>G{G}</title>
<style>body{font-family:sans-serif;margin:0;background:#FFF8EF;color:#1E2233}
h1{margin:0;padding:14px 16px;background:#FF6B5A;color:#fff;font-size:24px}
.c{background:#fff;margin:12px;padding:14px;border-radius:14px;box-shadow:0 2px 6px #0002}
.t{color:#777;font-size:15px}.big{font-size:44px;font-weight:bold}
.bar{height:16px;background:#eee;border-radius:8px}.bar div{height:16px;background:#3DA5F4;border-radius:8px;width:0}
button{font-size:17px;padding:8px 14px;border:0;border-radius:10px;background:#1E2233;color:#fff}</style></head>
<body><h1>G{G} 即時儀表板</h1><p class="t" style="margin:8px 16px">組長 {ID}｜序號 {SN}</p>
<div class="c"><div class="t">距離</div><div class="big" id="d">--</div><div class="bar"><div id="b"></div></div></div>
<div class="c"><div class="t">人體紅外線</div><div class="big" id="p">--</div></div>
<div class="c"><div class="t">連線品質（最近 20 次）</div><div id="q">--</div>
<p><button onclick="L=[]">重新統計</button> <span class="t" id="n"></span></p></div>
<script>
var L=[];
function $(i){return document.getElementById(i)}
async function tick(){
 var t=performance.now(),c=new AbortController(),k=setTimeout(function(){c.abort()},2000);
 try{var r=await fetch('/api',{signal:c.signal,cache:'no-store'});var d=await r.json();
  $('d').textContent=d.dist==null?'沒有回音':d.dist.toFixed(1)+' cm';
  $('b').style.width=(d.dist==null?0:Math.min(d.dist,100))+'%';
  $('p').textContent=d.pir?'有人在動！':'沒人';$('p').style.color=d.pir?'#E53935':'#999';
  $('n').textContent='Pico 被問了 '+d.n+' 次';L.push([1,performance.now()-t]);}
 catch(e){L.push([0,2000]);}
 clearTimeout(k);if(L.length>20)L.shift();
 var ok=L.filter(function(x){return x[0]}),ms=ok.map(function(x){return x[1]});
 $('q').innerHTML='成功 <b>'+ok.length+' / '+L.length+'</b>（'+Math.round(ok.length*100/L.length)+'%）<br>平均 <b>'+
  (ms.length?Math.round(ms.reduce(function(a,b){return a+b},0)/ms.length):'--')+' ms</b>｜最慢 <b>'+(ms.length?Math.round(Math.max.apply(null,ms)):'--')+' ms</b>';
 setTimeout(tick,1000);}
tick();
</script></body></html>"""
PAGE = PAGE.replace("{G}", "%02d" % web_cfg.GROUP).replace("{ID}", myid.STUDENT).replace("{SN}", myid.SN)

ap = web_cfg.start_ap()
s = web_cfg.open_server()
state = {"dist": None, "pir": 0,
         "n": 0, "clients": 0}
last = time.ticks_ms()


def update():
    # 每 0.2 秒量一次，存在 state 裡；手機來問就直接給最新的
    state["dist"] = sense.distance_cm()
    state["pir"] = 1 if sense.someone() else 0
    state["clients"] = web_cfg.clients(ap)
    sense.show([web_cfg.AP_SSID, "192.168.4.1", "",
                "D: " + sense.cm(state["dist"]),
                "PIR: " + ("YES" if state["pir"] else "no"),
                "phones: %d" % state["clients"],
                "asked: %d" % state["n"]])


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
        print(ip, "打開儀表板")
        web_cfg.reply(conn, PAGE)
    elif path == "/api":
        state["n"] += 1
        web_cfg.reply_json(conn, state)
    else:
        web_cfg.not_found(conn)
