# 01_beacon.py：BLE 名牌：Pico 每 0.1 秒廣播一次自己的名字，手機用 nRF Connect 掃描，看 RSSI 跟距離的關係
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import bluetooth, binascii, time
import ble_cfg

name = ble_cfg.NAME              # 例如 Pico-G05
ble = bluetooth.BLE()
ble.active(True)                 # 打開藍牙
adv = bytes((2, 0x01, 0x06, len(name) + 1, 0x09)) + name.encode()
ble.gap_advertise(100000, adv, connectable=False)       # 每 100000 微秒（0.1 秒）廣播一次，只廣播、不給連
mac = binascii.hexlify(ble.config("mac")[1], ":").decode()
print("藍牙位址：", mac.upper())
pkt = binascii.hexlify(adv, " ").decode()
print("廣播封包（%d bytes）：" % len(adv), pkt)
print("廣播中：", name, "｜打開 nRF Connect 的 SCAN 找它")
n = 0
while True:                      # 廣播是藍牙晶片自己在做，程式只要每 10 秒報平安
    time.sleep(10)
    n += 10
    print("已經廣播 %d 秒（大約 %d 次）" % (n, n * 10))
