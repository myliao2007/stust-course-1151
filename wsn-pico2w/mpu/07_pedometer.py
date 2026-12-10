# 07_pedometer.py：計步器：腳踩下去，加速度合起來會衝高；衝過門檻、再回到低點，算一步
import myid
import node, time

HIGH = 1.2                  # 合起來超過 1.2 g：一腳踩下去
LOW = 1.05                  # 回到 1.05 g 以下，才準備數下一步
GAP = 300                   # 兩步至少隔 300 ms
node.mpu_wake()
steps = 0
ready = True
start = time.ticks_ms()
last = start - GAP
print("麵包板貼在胸前，原地踏步 20 下…")
while True:
    a = node.mag(*node.accel())
    now = time.ticks_ms()
    gap = time.ticks_diff(now, last)
    if ready and a > HIGH and gap > GAP:
        steps += 1
        ready = False
        last = now
        node.blink(20)
        sec = time.ticks_diff(now, start) / 1000
        print("第 %2d 步  %.2f g  %5.1f 秒" % (steps, a, sec))
    elif a < LOW:
        ready = True
    time.sleep_ms(20)
