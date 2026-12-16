# 08_lock.py：藍牙密碼鎖：手機寫密碼，對了亮綠燈開鎖、10 秒後自動上鎖；錯 3 次鎖死 15 秒
import myid                      # 第一行：印出身份指紋
import ble_cfg, ble_uart, time

PIN = "0000"                     # ← 改成你們自己設的 4 位數密碼
OPEN_MS = 10000                  # 開鎖 10 秒後自動鎖回去
BLOCK_MS = 15000                 # 錯 3 次：鎖死 15 秒


def lock():
    ble_uart.color(255, 0, 0)    # 紅燈：鎖著
    print("[鎖著]")


ble_uart.start()
lock()
state = "LOCKED"                 # 三種狀態：LOCKED 鎖著、OPEN 開了、BLOCKED 鎖死
tries = 0                        # 連續錯幾次
since = time.ticks_ms()          # 進入現在這個狀態的時間
while True:
    msg = ble_uart.receive()
    now = time.ticks_ms()
    stay = time.ticks_diff(now, since)
    if state == "OPEN" and stay > OPEN_MS:
        state, since = "LOCKED", now
        lock()
        ble_uart.beep(200)
        ble_uart.send("AUTO LOCK")
    elif state == "BLOCKED":
        ble_uart.color(255 if now // 250 % 2 else 0, 0, 0)    # 紅燈一直閃
        if stay > BLOCK_MS:
            state, since, tries = "LOCKED", now, 0
            lock()
            ble_uart.send("TRY AGAIN")
    if msg:
        print("手機寫來：", msg)
        if state == "BLOCKED":
            left = (BLOCK_MS - stay) // 1000 + 1
            ble_uart.send("WAIT %ds" % left)
            print("[鎖死中，還要等 %d 秒]" % left)
        elif msg == PIN:
            state, since, tries = "OPEN", now, 0
            ble_uart.color(0, 255, 0)            # 綠燈：開了
            ble_uart.beep(60); time.sleep_ms(80); ble_uart.beep(60)
            ble_uart.send("OPEN")
            print("[開鎖！10 秒後自動上鎖]")
        elif msg.upper() == "L":
            state, since = "LOCKED", now
            lock()
            ble_uart.send("LOCKED")
        else:
            tries += 1
            ble_uart.beep(500)                   # 長長一聲：錯了
            ble_uart.send("WRONG %d/3" % tries)
            print("[密碼錯了 %d/3]" % tries)
            if tries >= 3:
                state, since = "BLOCKED", now
                ble_uart.send("BLOCKED 15s")
                print("[錯 3 次，鎖死 15 秒]")
    time.sleep_ms(30)
