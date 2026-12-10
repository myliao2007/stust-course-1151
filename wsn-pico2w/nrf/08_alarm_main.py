# 08_alarm_main.py：震動警報節點：平常每 10 秒報一次平安，一震動就馬上送警報（另存成板子上的 main.py）
import myid
import nrf_cfg, node, time

POWER = 3                    # 警報要確實送到：功率開最大
PERIOD = 10                  # 平常每 10 秒送一筆（省電、少佔頻道）
SHAKE = 0.5                  # 震動超過 0.5 g 就送警報
COOL = 1000                  # 兩次警報至少隔 1000 ms，不要一直洗版
node.mpu_wake()
t, p0 = node.pressure(30)
nrf = nrf_cfg.radio(POWER)
nrf.open_tx_pipe(nrf_cfg.ADDR)
for i in range(3):
    node.blink(150)
    time.sleep_ms(150)
seq = 0
last_send = time.ticks_ms() - PERIOD * 1000      # 開機馬上先送一筆
last_alarm = time.ticks_ms() - COOL


def report(kind, ax, ay, az):
    # 量其他感測值、包成封包送出去；警報只量 1 次氣壓，越快送出越好
    global seq
    seq += 1
    t, p = node.pressure(1 if kind == nrf_cfg.ALARM else 5)
    pitch, roll = node.tilt(ax, ay, az)
    soil = node.soil_pct(node.soil_raw())
    h = node.height(p, p0)
    s = node.shake(ax, ay, az)
    data = nrf_cfg.pack(kind, seq, myid.STUDENT,
                        soil, t, p, h, pitch, roll, s)
    r = nrf_cfg.send(nrf, data)
    node.blink(30 if r >= 0 else 400)
    return r


while True:
    ax, ay, az = node.accel()
    s = node.shake(ax, ay, az)
    now = time.ticks_ms()
    if s > SHAKE and time.ticks_diff(now, last_alarm) >= COOL:       # 事件：一震動就送
        r = report(nrf_cfg.ALARM, ax, ay, az)
        last_alarm = now
        res = "送到" if r >= 0 else "沒收到 ACK"
        print("#%d 震動警報 %.2f g → %s" % (seq, s, res))
    elif time.ticks_diff(now, last_send) >= PERIOD * 1000:          # 定時：時間到了才送
        r = report(nrf_cfg.DATA, ax, ay, az)
        last_send = now
        res = "送到" if r >= 0 else "沒收到 ACK"
        print("#%d 定時回報 → %s" % (seq, res))
    time.sleep_ms(20)
