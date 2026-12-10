# 05_gyro.py：陀螺儀：量每秒轉幾度，一直加起來就是轉了幾度（像轉方向盤一樣轉麵包板）
import myid
import node, time

print("WHO_AM_I：", hex(node.mpu_wake()))
print("放在桌上不要動，量 2 秒陀螺儀的偏差…")
bx, by, bz = node.gyro_cal(200)
print("偏差：X %+.2f  Y %+.2f  Z %+.2f °/s" % (bx, by, bz))
print("開始！麵包板平放，在桌上慢慢轉")
yaw = 0                     # 轉了幾度（往左轉是正的）
start = last = time.ticks_ms()
n = 0
while True:
    gx, gy, gz = node.gyro()
    now = time.ticks_ms()
    dt = time.ticks_diff(now, last) / 1000   # 隔了幾秒
    last = now
    yaw += gz * dt          # 轉速 × 時間 = 這一小段轉了幾度
    n += 1
    if n % 10 == 0:         # 大約每 0.2 秒印一次
        sec = time.ticks_diff(now, start) / 1000
        bar = "#" * min(30, int(abs(gz) / 10))   # 每 10 °/s 一格
        print("%5.1f 秒  轉速 %+6.1f °/s  轉了 %+6.1f °  %s"
              % (sec, gz, yaw, bar))
    time.sleep_ms(20)
