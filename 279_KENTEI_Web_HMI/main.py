"""KENTEI Web HMI / STA版 — DSW × 3 を DPL に表示する試験プログラム。

既存の物理I/Oには触れません。Wi-Fiの接続情報はwifi_config.pyへ。
"""
import time
from hmi import WebHMI, BIN, BCD
from wifi_config import WIFI_SSID, WIFI_PASSWORD

hmi = WebHMI(ssid=WIFI_SSID, password=WIFI_PASSWORD)
hmi.start()   # 教室Wi-FiへSTA接続 → DHCP取得 → URLをShellへ表示

while True:
    hmi.web_shori()            # HTTP要求を最大1件処理
    suuji = BIN(hmi.dsw_yomu())  # Web DSWのBCD4ビット→整数
    hmi.dpl12_hyouji(BCD(suuji * 3))  # 演算結果→BCD→2桁DPL
    time.sleep_ms(20)
