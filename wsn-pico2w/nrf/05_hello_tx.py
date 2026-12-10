# 05_hello_tx.py：nRF24L01+ 送的那一組：每秒送一筆打招呼封包（組號、序號、組長學號），看對方有沒有回 ACK
import myid
import nrf_cfg, time

nrf_cfg.show_pair()
nrf = nrf_cfg.radio()
nrf.open_tx_pipe(nrf_cfg.ADDR)            # 要送去的地址：這一對共用的 WSNxx
seq = ok = 0
while True:
    seq += 1
    data = nrf_cfg.pack(nrf_cfg.HELLO, seq, myid.STUDENT)
    r = nrf_cfg.send(nrf, data)           # 回傳重送次數；-1 是 8 次都沒收到 ACK
    if r >= 0:
        ok += 1
        print("第 %d 筆：送到了（重送 %d 次）" % (seq, r))
    else:
        print("第 %d 筆：沒收到 ACK" % seq)
    if seq % 10 == 0:
        rate = ok * 100 // seq
        print("── ACK 成功率：%d / %d = %d %%" % (ok, seq, rate))
    time.sleep(1)
