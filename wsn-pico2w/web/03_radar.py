# 03_radar.py：倒車雷達。OLED 顯示距離和長條，越近嗶得越快
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import sense, time

NEAR = 10                        # 10 公分以內：長音一直響
FAR = 50                         # 50 公分以外：不響

last_beep = time.ticks_ms()
last_print = 0
while True:
    d = sense.distance_cm()
    o = sense.screen()
    if o:
        o.fill(0)
        o.text("RADAR  (cm)", 0, 0)                       # 黃色區（最上面 16 列）
        o.text(sense.cm(d), 0, 24)
        sense.bar(o, 48, d, FAR)                          # 越遠越長
        o.show()
    if d is None or d > FAR:
        gap, sound = None, "不響"                         # 太遠或沒回音
    elif d <= NEAR:
        gap, sound = 0, "一直響"                          # 太近
    else:
        gap = int((d - NEAR) * 20)                        # 10～50 cm → 間隔 0～800 ms
        sound = "每 %d ms 嗶一聲" % gap
    now = time.ticks_ms()
    if gap == 0:
        sense.buzzer.value(1)
    elif gap and time.ticks_diff(now, last_beep) >= gap:
        sense.beep(40)
        last_beep = now
    else:
        sense.buzzer.value(0)
    if time.ticks_diff(now, last_print) >= 1000:          # 每秒印一次
        print("距離：", sense.cm(d), "|", sound)
        last_print = now
    time.sleep_ms(60)            # 超音波兩次至少隔 60 ms，回音才不會混在一起
