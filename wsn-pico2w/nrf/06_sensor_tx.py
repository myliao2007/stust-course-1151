# 06_sensor_tx.py：感測節點：每 2 秒量一次土壤、氣壓、傾斜、震動，包成一個封包送給隔壁組
import myid
import nrf_cfg, node, time

nrf_cfg.show_pair()
node.mpu_wake()
t, p0 = node.pressure(30)                 # 開機時的位置當作高度 0
nrf = nrf_cfg.radio()
nrf.open_tx_pipe(nrf_cfg.ADDR)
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
    res = "送到（重送 %d 次）" % r if r >= 0 else "沒收到 ACK"
    print("#%d 土 %d%%  %.1f°C  %.1f hPa  傾 %d°/%d° → %s"
          % (seq, soil, t, p / 100, pitch, roll, res))
    time.sleep(2)
