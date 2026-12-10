# 01_setup.py：連手機熱點裝 nRF24L01+ 驅動、I2C 掃描、檢查三個新模組都有回應、印出配對資訊
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import nrf_cfg

wlan = nrf_cfg.connect_hotspot()          # 用 nrf_cfg 第 1、2 行的熱點名稱和密碼
import mip
mip.install("nrf24l01")                   # 從網路下載 nRF24L01+ 驅動，存進板子的 /lib
print("nrf24l01 裝好了")
wlan.active(False)                        # 驅動裝好就不用上網了，手機熱點可以關掉

import node
print("I2C 掃描：", [hex(a) for a in node.i2c.scan()])   # 要看到 0x68（MPU-6050）和 0x76（BMP280）
print("MPU-6050 WHO_AM_I：", hex(node.mpu_wake()))       # 正版是 0x68
t, p = node.pressure()
print("BMP280：%.2f °C  %.2f hPa" % (t, p / 100))
print("土壤溼度讀值：", node.soil_raw())
nrf = nrf_cfg.radio()                     # 建立 nRF24L01+，線沒接好會在這裡出錯
print("nRF24L01+ 有回應")
nrf_cfg.show_pair()
