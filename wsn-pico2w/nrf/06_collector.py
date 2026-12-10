# 06_collector.py：收集端：收隔壁組節點的封包、拆開印成一行，用序號算掉了幾筆；每 10 秒印一次送達率（練習 6、7、8 都用這支）
import myid
import nrf_cfg, node, time

nrf_cfg.show_pair()
nrf = nrf_cfg.radio()
nrf.open_rx_pipe(1, nrf_cfg.ADDR)
nrf.start_listening()
print("收集端開始聽，等第 %d 組的節點…" % nrf_cfg.PARTNER)
start = w_start = time.ticks_ms()
last = None                  # 上一筆的序號
got = lost = 0               # 從頭到現在：收到幾筆、掉了幾筆
w_got = w_lost = 0           # 最近 10 秒


def clock():
    # 程式開始後過了幾分幾秒
    s = time.ticks_diff(time.ticks_ms(), start) // 1000
    return "%02d:%02d" % (s // 60, s % 60)


while True:
    if nrf.any():
        d = nrf_cfg.unpack(nrf.recv())
        seq = d["seq"]
        if last is not None and seq <= last:
            print("（節點重新開機，序號從頭算）")
            last = None
        miss = 0 if last is None else seq - last - 1     # 序號跳號：中間掉了幾筆
        last = seq
        got += 1
        lost += miss
        w_got += 1
        w_lost += miss
        g = d["group"]
        if d["kind"] == nrf_cfg.ALARM:
            print("%s 【警報】G%02d 第 %d 筆：震動 %.2f g（%s）"
                  % (clock(), g, seq, d["shake"], d["id"]))
            for i in range(3):               # 警報：LED 閃 3 下
                node.blink(80)
                time.sleep_ms(80)
        else:
            line = "%s G%02d #%d 土 %d%%" % (clock(), g, seq, d["soil"])
            line += " %.1f°C %.1f hPa" % (d["t"], d["pa"] / 100)
            line += " 高 %+.2f m" % d["h"]
            line += " 傾 %d°/%d°" % (d["pitch"], d["roll"])
            line += " 震 %.2f g" % d["shake"]
            if miss:
                line += "（掉了 %d 筆）" % miss
            print(line)
    if time.ticks_diff(time.ticks_ms(), w_start) >= 10000:
        if w_got + w_lost:
            rate = w_got * 100 // (w_got + w_lost)               # 最近 10 秒的送達率
            total = got * 100 // (got + lost)                    # 累計的送達率
            print("── 最近 10 秒：收到 %d、掉 %d，送達率 %d %%"
                  % (w_got, w_lost, rate), end="")
            print("｜累計 %d %%（%d / %d）" % (total, got, got + lost))
        else:
            print("── 最近 10 秒：一筆都沒收到")
        w_got = w_lost = 0
        w_start = time.ticks_ms()
    time.sleep_ms(10)
