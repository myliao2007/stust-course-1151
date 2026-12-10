# 01_setup.py：檢查三個感測器都有回應：I2C 掃描、MPU-6050 加速度和陀螺儀、BMP280、土壤溼度（不用上網）
import myid                      # 第一行：印出身份指紋（組長學號｜板子序號｜MAC）
import mpu_cfg, node

print("I2C 掃描：", [hex(a) for a in node.i2c.scan()])   # 要看到 0x68（MPU-6050）和 0x76（BMP280）
print("MPU-6050 WHO_AM_I：", hex(node.mpu_wake()))       # 正版是 0x68
ax, ay, az = node.accel()
print("加速度：%+.2f %+.2f %+.2f g" % (ax, ay, az))      # 平放時 Z 約 +1
gx, gy, gz = node.gyro_raw()
print("陀螺儀：%+.1f %+.1f %+.1f °/s" % (gx, gy, gz))    # 不動時都接近 0
t, p = node.pressure()
print("BMP280：%.2f °C  %.2f hPa" % (t, p / 100))
print("土壤溼度讀值：", node.soil_raw())
print("第 %d 組｜練習 8 的 Wi-Fi：%s" % (mpu_cfg.GROUP, mpu_cfg.AP_SSID))
