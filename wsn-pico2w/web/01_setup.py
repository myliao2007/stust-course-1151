# 01_setup.py：連手機熱點、安裝 OLED 驅動 ssd1306、I2C 掃描、OLED 秀出身份
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import web_cfg, time

wlan = web_cfg.connect_hotspot()          # 用 web_cfg 第 1、2 行的熱點名稱和密碼
print("訊號強度 RSSI：", wlan.status("rssi"), "dBm")
import mip
mip.install("ssd1306")                    # 從網路下載 OLED 驅動，存進板子的 /lib
print("ssd1306 裝好了")
wlan.active(False)                        # 驅動裝好就不用上網了，手機熱點可以關掉

import sense
found = [hex(a) for a in sense.i2c.scan()]
print("I2C 掃描：", found)                # 要看到 0x3c（OLED）；11/26 的 BH1750 還在就會多一個 0x23
sense.show(["WSN  G%02d" % web_cfg.GROUP,
            "",
            myid.STUDENT,
            myid.SN[:16],
            "",
            "OLED OK!"])
print("OLED 應該亮了：G%02d、學號、序號" % web_cfg.GROUP)
