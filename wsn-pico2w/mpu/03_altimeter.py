# 03_altimeter.py：BMP280 氣壓高度計：先在桌上歸零，再拿到地上、舉高，看高度差
import myid
import node, time

print("放在桌上不要動，量 3 秒當基準…")
t, p0 = node.pressure(60)
print("基準：%.2f °C  %.2f hPa（這裡算 0 公尺）" % (t, p0 / 100))
start = time.ticks_ms()
while True:
    t, p = node.pressure(10)
    h = node.height(p, p0)
    bar = "#" * max(0, min(20, round(abs(h) * 10)))      # 每 10 公分一格
    sec = time.ticks_diff(time.ticks_ms(), start) // 1000
    arrow = "↑" if h >= 0 else "↓"
    print("%3d 秒  %.2f hPa  高度 %+.2f m  %s"
          % (sec, p / 100, h, arrow + bar))
    time.sleep(0.5)
