# 02_check.py：新零件自我檢查（超音波量 5 次、蜂鳴器嗶 2 聲、人體紅外線看 20 秒）
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import sense, time

print("超音波：手放在感測器前面，慢慢拉遠")
for k in range(5):
    d = sense.distance_cm()
    print("第%d次：" % (k + 1), sense.cm(d))    # ---- 表示沒有回音
    time.sleep(1)

print("蜂鳴器：嗶兩聲")
for k in range(2):
    sense.beep(150)
    time.sleep_ms(150)

print("人體紅外線：看 20 秒（有人走動、再停下來）")
last = None
t0 = time.time()
while time.time() - t0 < 20:
    now = sense.someone()
    if now != last:                       # 狀態變了才印
        sec = time.time() - t0
        print("%2d 秒：" % sec, "有人！" if now else "沒人")
        last = now
    time.sleep_ms(100)
print("檢查完成")
