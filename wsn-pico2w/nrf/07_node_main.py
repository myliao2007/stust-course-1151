# 07_node_main.py：電池節點：另存到板子、檔名打 main.py；拔掉 USB、接上電池，開機就自己跑
import myid
import nrf_cfg, node, time

POWER = 0                    # 發射功率 0 最小（-18 dBm）：在走廊就看得到距離的影響
PERIOD = 1                   # 每 1 秒送一筆
node.mpu_wake()
t, p0 = node.pressure(30)    # 開機的位置當作高度 0
nrf = nrf_cfg.radio(POWER)
nrf.open_tx_pipe(nrf_cfg.ADDR)
for i in range(3):           # 開機閃 3 下：程式開始跑了
    node.blink(150)
    time.sleep_ms(150)
seq = 0
while True:
    seq += 1
    t, p = node.pressure(5)
    ax, ay, az = node.accel()
    pitch, roll = node.tilt(ax, ay, az)
    soil = node.soil_pct(node.soil_raw())
    h = node.height(p, p0)
    s = node.shake(ax, ay, az)
    data = nrf_cfg.pack(nrf_cfg.DATA, seq, myid.STUDENT,
                        soil, t, p, h, pitch, roll, s)
    r = nrf_cfg.send(nrf, data)
    node.blink(30 if r >= 0 else 400)     # 送到閃一下；沒收到 ACK 亮久一點
    res = "送到（重送 %d 次）" % r if r >= 0 else "沒收到 ACK"
    print("#%d %s" % (seq, res))          # 接著電腦時才看得到
    time.sleep(PERIOD)
