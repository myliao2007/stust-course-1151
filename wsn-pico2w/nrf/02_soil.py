# 02_soil.py：土壤溼度校正：先放空氣中、再插進水裡，記下兩個讀值，填到 nrf_cfg.py 第 4、5 行
import myid
import nrf_cfg, node, time

print("DRY =", nrf_cfg.DRY, "  WET =", nrf_cfg.WET)
print("前 10 秒放在空氣中，後 10 秒插進水裡（白線以上不能碰水）")
for i in range(20):
    raw = node.soil_raw()
    volt = raw * 3.3 / 65535
    pct = node.soil_pct(raw)
    print("%2d 秒  讀值 %5d  電壓 %.2f V  溼度 %3d %%"
          % (i + 1, raw, volt, pct))
    time.sleep(1)
print("讀值填回 nrf_cfg.py：空氣 → DRY、水裡 → WET")
