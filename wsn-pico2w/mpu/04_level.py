# 04_level.py：MPU-6050 數位水平儀＋震動偵測：傾斜角度、水平了沒、有沒有在震
import myid
import node, time

print("WHO_AM_I：", hex(node.mpu_wake()))
SHAKE = 0.3                 # 震動超過 0.3 g 就算「在震」
last_lv = last_sh = None
n = 0
while True:
    ax, ay, az = node.accel()
    pitch, roll = node.tilt(ax, ay, az)
    s = node.shake(ax, ay, az)
    level = abs(pitch) <= 2 and abs(roll) <= 2
    moving = s > SHAKE
    if level != last_lv:
        print(">> 水平了！" if level else ">> 歪了")
        last_lv = level
    if moving != last_sh:
        print(">> 震動！%.2f g" % s if moving else ">> 停下來了")
        last_sh = moving
    n += 1
    if n % 5 == 0:          # 每 0.5 秒印一次數字
        print("ax %+.2f  ay %+.2f  az %+.2f g" % (ax, ay, az), end="")
        print("｜前後 %+3d°  左右 %+4d°｜震動 %.2f g" % (pitch, roll, s))
    time.sleep_ms(100)
