# 05_hello_rx.py：nRF24L01+ 收的那一組：一直聽，收到就拆開印出是哪一組、第幾筆、組長學號
import myid
import nrf_cfg, time

nrf_cfg.show_pair()
nrf = nrf_cfg.radio()
nrf.open_rx_pipe(1, nrf_cfg.ADDR)         # 用 pipe 1 聽這一對的地址
nrf.start_listening()                     # 開始聽：收到會自動回 ACK
print("開始聽，等第 %d 組送過來…" % nrf_cfg.PARTNER)
n = 0
while True:
    if nrf.any():
        buf = nrf.recv()                  # 一次拿 32 個位元組
        d = nrf_cfg.unpack(buf)
        n += 1
        head = " ".join("%02X" % b for b in buf[:4])
        kind = nrf_cfg.KIND[d["kind"]]
        print("收到第 %d 個（%d 位元組，開頭 %s）："
              % (n, len(buf), head), end="")
        print("G%02d 第 %d 筆 %s｜學號 %s"
              % (d["group"], d["seq"], kind, d["id"]))
    time.sleep_ms(10)
