GROUP = 99                  # ← 第 1 行：改成你們的組號（藍牙名稱靠它，例如第 5 組是 Pico-G05）
# 上面一行改好就好，下面不用動
NAME = "Pico-G%02d" % GROUP          # 主板 Pico 的藍牙名稱：練習 1～5、8 手機找它
BOX = "Box-G%02d" % GROUP            # 第二片 Pico（寶箱）的名稱：練習 6、7 用 Pico 找它
RGB = (6, 7, 8)                      # RGB LED 的 R、G、B 接 GP6、GP7、GP8
BUZZER = 11                          # 有源蜂鳴器 I/O 接 GP11（高電位就響）
