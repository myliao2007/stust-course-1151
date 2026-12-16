# 藍牙 BLE：手機和 Pico 說話（Pico 2 W／MicroPython）

無線感測網路協定與應用（Pico 2W 版）上機範例程式。

## 先存進主板 Pico 的三個檔

| 檔案 | 要改嗎 | 說明 |
|---|---|---|
| `myid.py` | 第 4 行改成組長學號 | 身份指紋：每個程式第一行都會印出來 |
| `ble_cfg.py` | 第 1 行 `GROUP` 改成你們的組號 | 藍牙名稱靠它：第 5 組是 Pico-G05、寶箱 Box-G05 |
| `ble_uart.py` | 不用改 | 藍牙小工具：開 UART 服務、收手機寫的字、通知手機、掃描 |

在 Thonny「另存新檔」選 Raspberry Pi Pico 存進去。其他程式不用存，打開按執行。

## 練習

| 練習 | 程式 | 做什麼 |
|---|---|---|
| 1 | `01_beacon.py` | BLE 名牌：每 0.1 秒廣播名字，手機用 nRF Connect 掃描看 RSSI |
| 2 | `02_led.py` | 手機在 UART RX（6E400002，按 ↑）寫 A 開燈、B 關燈 |
| 3 | `03_notify.py` | Pico 每秒把次數和晶片溫度通知手機（手機要訂閱 TX：6E400003 按 ↓） |
| 4 | `04_rgb.py` | RGB 調色盤：寫 R、G、B、Y、C、M、W、0、#FF8000、P（派對） |
| 5 | `05_morse.py` | 摩斯密碼機：寫 SOS，蜂鳴器和藍燈打出來 |
| 6 | `box.py`、`06_radar.py` | 第二片 Pico 存 box.py 為 main.py 當寶箱；主板掃描排名 |
| 7 | `07_hunt.py` | 熱冷尋寶：寶箱越近嗶越快，燈從藍變紅 |
| 8 | `08_lock.py` | 藍牙密碼鎖：第 5 行 `PIN` 改成你們自己的 4 位數 |

`box.py` 是給第二片 Pico 的：第 1 行改組號，另存到那片 Pico、檔名打 `main.py`，插上電就會自己廣播。寶箱插電腦 USB 或手機充電頭；插行動電源的話，Pico 吃的電太少，行動電源大約一分鐘就會自己斷電。

## 接線

RGB LED（共陰）：R、G、B 接 GP6、GP7、GP8，− 接 GND。有源蜂鳴器：VCC 接 3V3、I/O 接 GP11、GND 接 GND。

手機 App：nRF Connect for Mobile（iPhone、Android 都有，免費）。iPhone 版按 Connect 以後先停在第 1 個分頁，要點上面第 2 個分頁 ☰ 才看得到服務；寫字選 UTF-8。
- 接線圖：[wiring_ble_830.png](wiring_ble_830.png)
