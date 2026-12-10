# 06_fusion.py：互補濾波：加速度計不會飄但一晃就亂跳，陀螺儀不怕晃但會慢慢飄，兩個混在一起取長補短
import myid
import node, math, time

K = 0.98                    # 相信陀螺儀 98 %、加速度計 2 %
node.mpu_wake()
print("放在桌上不要動，校正陀螺儀…")
node.gyro_cal(200)
ax, ay, az = node.accel()
acc = math.atan2(ay, az) * 180 / math.pi
gyro_only = fused = acc     # 三個都從同一個角度出發
start = last = time.ticks_ms()
n = 0
print("秒     加速度計  陀螺儀  互補濾波（左右傾，度）")
while True:
    ax, ay, az = node.accel()
    gx, gy, gz = node.gyro()
    now = time.ticks_ms()
    dt = time.ticks_diff(now, last) / 1000
    last = now
    acc = math.atan2(ay, az) * 180 / math.pi     # 只看重力
    gyro_only += gx * dt                         # 只看陀螺儀
    fused = K * (fused + gx * dt) + (1 - K) * acc
    n += 1
    if n % 10 == 0:
        sec = time.ticks_diff(now, start) / 1000
        print("%5.1f  %+7.1f  %+7.1f  %+7.1f"
              % (sec, acc, gyro_only, fused))
    time.sleep_ms(20)
