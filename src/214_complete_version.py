#
# 令和 7 年度 技能検定 3 級【完全版】
#

from machine import Pin
import time

# 入力ピン
LS1 = Pin(17, Pin.IN)
LS2 = Pin(18, Pin.IN)

PB1 = Pin(19, Pin.IN)
PB2 = Pin(21, Pin.IN)
PB3 = Pin(22, Pin.IN)
PB4 = Pin(23, Pin.IN)
PB5 = Pin(27, Pin.IN)

# モード切替
# 使わない SS1 = Pin(32, Pin.IN)
SS0 = Pin(33, Pin.IN)

# 出力ピン
RY1 = Pin(2, Pin.OUT)    # コンベア左行
RY2 = Pin(4, Pin.OUT)    # コンベア右行
PL1 = Pin(5, Pin.OUT)
PL2 = Pin(12, Pin.OUT)
PL3 = Pin(13, Pin.OUT)
PL4 = Pin(14, Pin.OUT)

#
# 安全のため、出力ピンは初期化時に OFF にする
#
for output in [RY1, RY2, PL1, PL2, PL3, PL4]:
    output.off()
#
# モード初期化処理
#
if SS0.value() == 1:
    mode = "自動"
elif SS0.value() == 0:
    mode = "手動"

#
# 状態初期化処理
#
state = "OFF"

# 時間のカウント用変数
count_left = 0       # 左端停止時間
count_right = 0      # 右端停止時間
count_pb3 = 0        # PB3 を押している時間
count_pl1 = 0        # PL1 点滅用

# 終了要求用変数
finish_flag = False

while True:
    if PB5.value() == 0:
        state = "EMERGENCY"

    if state == "EMERGENCY":
        RY1.off()
        RY2.off()
        PL1.off()
        PL2.off()
        PL3.off()
        PL4.on()
        
        if PB5.value() == 1 and PB4.value() == 1:
            if SS0.value() == 1:
                mode = "自動"
            elif SS0.value() == 0:
                mode = "手動"
            state = "OFF"                
            PL4.off()

    elif mode == "手動":

        if PB3.value() == 1:
            PL2.off()
            PL3.on()
            RY2.off()
            RY1.on()
        
        elif PB2.value() == 1:
            PL2.on()
            PL3.off()
            RY1.off()
            RY2.on()
        
        else:
            PL2.off()
            PL3.off()
            RY1.off()
            RY2.off()
            
            #
            # どちらも押してないときだけ、SS0 を読み取る
            #
            if SS0.value() == 1:
                mode = "自動"
            elif SS0.value() == 0:
                mode = "手動"
                
    elif mode == "自動":
        # --------------------------------
        # OFF：自動サイクル停止中
        # --------------------------------
        if state == "OFF":

            RY1.off()
            RY2.off()
            PL1.off()

            finish_flag = False
            count_pb3 = 0
            count_pl1 = 0
            
            if SS0.value() == 1:
                mode = "自動"
            elif SS0.value() == 0:
                mode = "手動"
            
            # 右端にパレットがあり、PB1 を押したら開始
            if mode == "自動" and LS1.value() == 1 and PB1.value() == 1:
                print("AUTO START")
                state = "MOVE_LEFT"


        # --------------------------------
        # ① コンベア左行
        # --------------------------------
        elif state == "MOVE_LEFT":

            RY2.off()
            RY1.on()

            # 左端に到着
            if LS2.value() == 1:
                RY1.off()
                count_left = 0
                state = "WAIT_LEFT"


        # --------------------------------
        # ② 左端で約 1 秒停止
        # --------------------------------
        elif state == "WAIT_LEFT":

            count_left += 1

            # 100 ms × 10 = 約 1 秒
            if count_left >= 10:
                count_left = 0
                state = "MOVE_RIGHT"


        # --------------------------------
        # ③ コンベア右行
        # --------------------------------
        elif state == "MOVE_RIGHT":

            RY1.off()
            RY2.on()
    
            # 右端に到着
            if LS1.value() == 1:
                RY2.off()
                count_right = 0
                state = "WAIT_RIGHT"


        # --------------------------------
        # ④ 右端で約 3 秒停止
        # --------------------------------
        elif state == "WAIT_RIGHT":

            count_right += 1

            # 100 ms × 30 = 約 3 秒
            if count_right >= 30:
                count_right = 0

                if finish_flag:
                    print("AUTO FINISH")
                    state = "OFF"
                else:
                    state = "MOVE_LEFT"


        # --------------------------------
        # 自動サイクル中の共通処理
        # elif じゃないよ！！！！
        # if ね！
        # --------------------------------
        if state == "MOVE_LEFT" or state == "WAIT_LEFT" or state == "MOVE_RIGHT" or state == "WAIT_RIGHT":
            
            # PB3 を約 2 秒押したら終了要求
            if not finish_flag:
                if PB3.value() == 1:
                    count_pb3 += 1
                    if count_pb3 >= 20:			# 100 ms × 20 = 約 2 秒
                        finish_flag = True
                        count_pl1 = 0
                        print("*** FINISH REQUEST ***")
                else:
                    count_pb3 = 0

            if not finish_flag:	# 終了要求なし
                PL1.on()

            else:				# 終了要求あり
                count_pl1 += 1
                # 100 ms × 5 = 約 0.5 秒
                if count_pl1 >= 5:
                    PL1.value(not PL1.value())
                    count_pl1 = 0

    # 1 ループ約 100 ms
    time.sleep_ms(100)
    
