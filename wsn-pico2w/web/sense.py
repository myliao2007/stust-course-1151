# sense.py：今天四個新零件的小工具（超音波、人體紅外線、蜂鳴器、OLED），腳位和「零件認識」那份一樣
from machine import Pin, I2C, time_pulse_us
import time

trig = Pin(12, Pin.OUT, value=0)      # HC-SR04 Trig → GP12（j16）
echo = Pin(13, Pin.IN)                # HC-SR04 Echo → GP13（j17）
pir = Pin(14, Pin.IN)                 # HC-SR501 OUT → GP14（j19）
buzzer = Pin(11, Pin.OUT, value=0)    # 蜂鳴器 I/O → GP11（j15），一開始先關
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400000)   # OLED 和 BH1750 共用 GP4、GP5


def distance_cm():
    # 叫超音波發一聲，量回音多久回來，換成公分；沒有回音就回傳 None
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)
    t = time_pulse_us(echo, 1, 30000)
    if t < 0:
        return None
    return round(t * 0.0343 / 2, 1)


def someone():
    # 人體紅外線：有人在動是 True
    return pir.value() == 1


def cm(d):
    # 把距離變成要顯示的字：None（沒有回音）顯示成 ----
    return "----" if d is None else "%.1f cm" % d


def beep(ms=100):
    # 嗶一聲（會停在這裡 ms 毫秒）
    buzzer.value(1)
    time.sleep_ms(ms)
    buzzer.value(0)


_oled = None


def screen():
    # 第一次用到才建立 OLED；沒接好就回傳 None，網頁照樣能跑
    global _oled
    if _oled is None:
        try:
            import ssd1306
            _oled = ssd1306.SSD1306_I2C(128, 64, i2c)
        except ImportError:
            print("找不到 ssd1306：先跑 01_setup.py 安裝驅動")
            _oled = False
        except OSError:
            print("OLED 沒有回應：檢查 VCC、GND、SDA、SCL")
            _oled = False
    return _oled or None


def show(lines):
    # 在 OLED 上一行一行寫字：最多 8 行、每行 16 個英數字（中文顯示不出來）
    o = screen()
    if not o:
        return
    o.fill(0)
    for i, t in enumerate(lines[:8]):
        o.text(str(t)[:16], 0, i * 8)
    o.show()


def bar(o, y, value, full):
    # 在第 y 列畫一條長條：value 越大越長（full 是滿格的值）
    w = 0 if value is None else int(min(value, full) * 128 / full)
    o.rect(0, y, 128, 8, 1)
    o.fill_rect(0, y, w, 8, 1)
