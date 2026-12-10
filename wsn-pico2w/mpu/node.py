# node.py：今天三個感測器的小工具（土壤溼度、BMP280 氣壓、MPU-6050 六軸），腳位和「零件認識」那份一樣
from machine import Pin, I2C, ADC
import time, math, struct
import mpu_cfg

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)   # BMP280、MPU-6050 都接 GP4（SDA）、GP5（SCL）
soil_adc = ADC(26)                                   # 土壤溼度 AOUT → GP26（ADC0）
led = Pin("LED", Pin.OUT, value=0)                   # 板子上的小 LED：計步、警報用


# ---------------------------------------------------------------- 土壤溼度
def soil_raw():
    # 讀 8 次取平均（0～65535）：越濕，數字越小
    total = 0
    for i in range(8):
        total += soil_adc.read_u16()
        time.sleep_ms(2)
    return total // 8


def soil_pct(raw):
    # 讀值換成溼度 %：DRY（空氣）是 0 %，WET（手握住）是 100 %
    dry, wet = mpu_cfg.DRY, mpu_cfg.WET
    pct = (dry - raw) * 100 / (dry - wet)
    return max(0, min(100, round(pct)))


# ---------------------------------------------------------------- BMP280 氣壓
class BMP280:
    def __init__(self):
        found = i2c.scan()
        self.addr = 0x76 if 0x76 in found else 0x77      # SDO 接低是 0x76，接高是 0x77
        cid = i2c.readfrom_mem(self.addr, 0xD0, 1)[0]
        if cid not in (0x58, 0x60):                      # 0x58 是 BMP280，0x60 是 BME280（也能用）
            raise OSError("找不到 BMP280（晶片 ID 是 %s）" % hex(cid))
        c = struct.unpack("<HhhHhhhhhhhh", i2c.readfrom_mem(self.addr, 0x88, 24))
        self.T = c[0:3]                                  # 溫度校正參數 dig_T1～T3（每顆晶片不一樣）
        self.P = c[3:12]                                 # 氣壓校正參數 dig_P1～P9
        i2c.writeto_mem(self.addr, 0xF5, b"\x10")        # 濾波 ×16：數字比較穩
        i2c.writeto_mem(self.addr, 0xF4, b"\x57")        # 溫度量 2 次、氣壓量 16 次取平均、連續量
        time.sleep_ms(100)

    def read(self):
        # 回傳（溫度 °C, 氣壓 Pa）；用 Bosch 規格書的整數公式，結果每次都一樣準
        d = i2c.readfrom_mem(self.addr, 0xF7, 6)
        adc_p = (d[0] << 12) | (d[1] << 4) | (d[2] >> 4)
        adc_t = (d[3] << 12) | (d[4] << 4) | (d[5] >> 4)
        t1, t2, t3 = self.T
        v1 = (((adc_t >> 3) - (t1 << 1)) * t2) >> 11
        v2 = (((((adc_t >> 4) - t1) * ((adc_t >> 4) - t1)) >> 12) * t3) >> 14
        fine = v1 + v2
        temp = ((fine * 5 + 128) >> 8) / 100
        p1, p2, p3, p4, p5, p6, p7, p8, p9 = self.P
        v1 = fine - 128000
        v2 = v1 * v1 * p6 + ((v1 * p5) << 17) + (p4 << 35)
        v1 = ((v1 * v1 * p3) >> 8) + ((v1 * p2) << 12)
        v1 = (((1 << 47) + v1) * p1) >> 33
        if v1 == 0:
            return temp, 0
        p = 1048576 - adc_p
        p = (((p << 31) - v2) * 3125) // v1
        v1 = (p9 * (p >> 13) * (p >> 13)) >> 25
        v2 = (p8 * p) >> 19
        p = ((p + v1 + v2) >> 8) + (p7 << 4)
        return temp, p / 256


_baro = None


def baro():
    # 第一次用到才建立 BMP280
    global _baro
    if _baro is None:
        _baro = BMP280()
    return _baro


def pressure(n=10):
    # 量 n 次取平均：回傳（溫度 °C, 氣壓 Pa）
    st = sp = 0
    for i in range(n):
        t, p = baro().read()
        st += t
        sp += p
        time.sleep_ms(40)
    return st / n, sp / n


RHO_G = 11.8   # 空氣密度 1.2 kg/m³ × 重力 9.8 m/s² ≈ 11.8：每往上 1 公尺，氣壓少約 11.8 Pa


def height(p, p0):
    # 和基準點 p0 比，高了幾公尺（P = ρgh 倒過來算）
    return (p0 - p) / RHO_G


# ---------------------------------------------------------------- MPU-6050 六軸
MPU = 0x68
GB = [0.0, 0.0, 0.0]     # 陀螺儀的偏差（gyro_cal 量出來）


def mpu_wake():
    # 一通電是睡著的：寫 0 到 0x6B 叫醒，再設定濾波和量程
    i2c.writeto_mem(MPU, 0x6B, b"\x00")
    i2c.writeto_mem(MPU, 0x1A, b"\x03")        # 低通濾波：數字比較不會亂跳
    i2c.writeto_mem(MPU, 0x1B, b"\x00")        # 陀螺儀 ±250 °/s：131 = 1 °/s
    i2c.writeto_mem(MPU, 0x1C, b"\x10")        # 加速度 ±8 g：4096 = 1 g
    time.sleep_ms(50)
    return i2c.readfrom_mem(MPU, 0x75, 1)[0]    # WHO_AM_I：正版是 0x68


def accel():
    # 三軸加速度，單位 g（量程 ±8 g：4096 = 1 g，跌倒撞擊也量得到）
    raw = i2c.readfrom_mem(MPU, 0x3B, 6)          # 從 0x3B 開始連讀 6 個位元組
    ax, ay, az = struct.unpack(">3h", raw)       # 每 2 個位元組一個軸
    return ax / 4096, ay / 4096, az / 4096


def gyro_raw():
    # 三軸角速度，單位 °/s（每秒轉幾度），還沒扣掉偏差
    raw = i2c.readfrom_mem(MPU, 0x43, 6)          # 陀螺儀從 0x43 開始
    gx, gy, gz = struct.unpack(">3h", raw)
    return gx / 131, gy / 131, gz / 131


def gyro_cal(n=200):
    # 放著不動量 n 次取平均：靜止時讀到的就是偏差
    sx = sy = sz = 0
    for i in range(n):
        gx, gy, gz = gyro_raw()
        sx += gx
        sy += gy
        sz += gz
        time.sleep_ms(10)
    GB[0], GB[1], GB[2] = sx / n, sy / n, sz / n
    return GB


def gyro():
    # 扣掉偏差的角速度：不動的時候應該很接近 0
    gx, gy, gz = gyro_raw()
    return gx - GB[0], gy - GB[1], gz - GB[2]


def tilt(ax, ay, az):
    # 用重力分到各軸的大小算傾斜角（度）：pitch 前後傾、roll 左右傾
    side = math.sqrt(ay * ay + az * az)          # Y、Z 合起來的大小
    pitch = math.atan2(ax, side) * 180 / math.pi
    roll = math.atan2(ay, az) * 180 / math.pi
    return round(pitch), round(roll)


def mag(ax, ay, az):
    # 三軸合起來的大小（g）：靜止 1 g、在掉接近 0、撞到會很大
    return math.sqrt(ax * ax + ay * ay + az * az)


def shake(ax, ay, az):
    # 震動有多大：合起來的大小減掉 1 g（靜止時約等於 0）
    return abs(mag(ax, ay, az) - 1)


def blink(ms=30):
    # 板子上的 LED 閃一下
    led.value(1)
    time.sleep_ms(ms)
    led.value(0)
