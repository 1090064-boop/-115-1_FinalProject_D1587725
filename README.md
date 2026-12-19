智慧宿舍環境監測與高溫提醒系統


###程式碼:

import network, time, json, dht
from machine import Pin
from umqtt.simple import MQTTClient

STUDENT_ID = "D1587725"
WIFI_SSID = "Dircz"
WIFI_PASS = "0514bill"

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
MQTT_USER = "aita"
MQTT_PASS = "AITAb109"

DHT_PIN = 4
BUZZER_PIN = 13
INTERVAL = 10
LIMIT = 30

CLIENT_ID = STUDENT_ID.encode()
TOPIC = (STUDENT_ID + "/aita/esp32/dht11").encode()
CMD_TOPIC = (STUDENT_ID + "/aita/esp32/cmd").encode()

sensor = dht.DHT11(Pin(DHT_PIN))
buzzer = Pin(BUZZER_PIN, Pin.OUT, value=1)

mode = "auto"


def wifi_connect():
    wlan = network.WLAN(network.STA_IF)

    wlan.active(False)
    time.sleep(2)

    wlan.active(True)
    time.sleep(2)

    if not wlan.isconnected():
        wlan.connect(WIFI_SSID, WIFI_PASS)

        for _ in range(20):
            if wlan.isconnected():
                break

            time.sleep(1)

    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi connect failed")

    print("Wi-Fi IP:", wlan.ifconfig()[0])

    return wlan
    """接收蜂鳴器控制指令。"""
    global mode

    print("Received:", topic, msg)

    if msg == b"buzzer_on":
        mode = "on"
        buzzer.value(0)

    elif msg == b"buzzer_off":
        mode = "off"
        buzzer.value(1)

    elif msg == b"auto":
        mode = "auto"
def mqtt_callback(topic, msg):
    global mode

    print("Received:", topic, msg)

    if msg == b"buzzer_on":
        mode = "on"
        buzzer.value(0)

    elif msg == b"buzzer_off":
        mode = "off"
        buzzer.value(1)

    elif msg == b"auto":
        mode = "auto"


def mqtt_connect():
    """連接 MQTT Broker 並訂閱控制主題。"""
    c = MQTTClient(
        CLIENT_ID,
        MQTT_BROKER,
        port=MQTT_PORT,
        user=MQTT_USER,
        password=MQTT_PASS,
        keepalive=60
    )

    c.set_callback(mqtt_callback)
    c.connect()
    c.subscribe(CMD_TOPIC, qos=1)

    print("MQTT connected:", MQTT_BROKER)
    return c


def check_temperature(t):
    """依照目前模式控制蜂鳴器。"""
    if mode == "on":
        buzzer.value(0)

    elif mode == "off":
        buzzer.value(1)

    elif t > LIMIT:
        buzzer.value(0)

    else:
        buzzer.value(1)

    return buzzer.value() == 0


def main():
    """執行感測、警報及 MQTT 通訊。"""
    client = None

    while True:

        try:
            sensor.measure()
            t = sensor.temperature()
            h = sensor.humidity()

        except OSError as e:
            print("DHT11 read error:", e)
            buzzer.value(1)
            time.sleep(2)
            continue

        alarm = check_temperature(t)

        print("Temperature: {:.1f} C".format(t))
        print("Humidity: {:.1f} %".format(h))
        print("Alarm:", alarm)

        payload = json.dumps({
            "temp": t,
            "hum": h
        })

        try:
            if client is None:
                wifi_connect()
                client = mqtt_connect()

            client.check_msg()
            client.publish(TOPIC, payload)

            print("Published:", payload)

        except Exception as e:
            print("MQTT error:", e)

            if client is not None:
                try:
                    client.disconnect()
                except Exception:
                    pass

            client = None

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()


1. 專題名稱與說明

    專題名稱:智慧宿舍環境監測與高溫提醒系統

    說明:透過即時溫濕度監測與高溫警報，協助宿舍學生判斷適合開啟冷氣的時機，兼顧節省電費與居住舒適度

    基本功能:

   (一)即時讀取溫度及濕度
   (二)攝氏與華氏溫度轉換
   (三)高溫蜂鳴器警報
   (四)MQTT 資料發布及訂閱
   (五)Node-RED 即時數據顯示
   (六)Python 感測資料紀錄及統計
   (七)感測器及網路異常處理

2. 解決的情景和使用者故事

    環境與痛點:許多住宿學生為了節省電費，平時會盡量使用電風扇或開窗通風，而不願意頻繁開啟冷氣。然而，當室內溫度逐漸升高時，學生可能因為專注於讀書或使用電腦，而沒有察覺環境已經過於悶熱。目前學生大多依靠自身體感判斷是否需要開啟冷氣，但每個人對溫度的感受不同，缺乏客觀的判斷依據，也容易造成室友之間對於是否開啟冷氣產生不同意見因此，本專題希望透過即時溫濕度監測，在室內溫度超過設定門檻時主動發出警報，提供學生客觀的參考依據，協助判斷是否需要開啟冷氣或改善通風。

    使用者故事:身為一名宿舍住宿生，常常室友為了節省電費，平時不太願意開啟冷氣，我希望當室內溫度超過 30°C 時，系統能透過蜂鳴器主動發出提醒，因為我希望能以客觀的溫度數據作為開啟冷氣的參考依據，在節省電費的同時維持舒適的居住環境減少室友之間因是否開冷氣而產生的意見分歧

3. 硬體清單與接線表

# 3. 硬體清單與接線表

## 3.1 硬體清單

元件名稱 / 型號或規格 * 數量 / 功能

主控制器 / ESP32 * 1 / 讀取感測資料、控制蜂鳴器及 MQTT 通訊

溫濕度感測器 / DHT11 * 1 / 偵測宿舍環境溫度及濕度

蜂鳴器 / 三腳位蜂鳴器模組 * 1 / 溫度超過設定門檻時發出聲音提醒

麵包板 / 麵包板 * 1 / 固定元件及連接電路

杜邦線 / 杜邦線 * 9 / 連接各硬體元件

USB 傳輸線 / USB * 1 / 供電及程式傳輸

電阻 / 電阻 * 1 / 維持 DHT11 資料訊號穩定

### 3.2 硬體接線表

![alt text](image-1.png)

元件名稱 / 元件腳位 / 連接位置

ESP32 / 3.3V / 麵包板正極（+）

ESP32 / GND / 麵包板負極（-）

DHT11 / VCC / 麵包板正極（+）

DHT11 / DATA / ESP32 GPIO 4

DHT11 / GND / 麵包板負極（-）

蜂鳴器 / VCC / 麵包板正極（+）

蜂鳴器 / I/O / ESP32 GPIO 13

蜂鳴器 / GND / 麵包板負極（-）

上拉電阻 / 一端 / DHT11 DATA

上拉電阻 / 另一端 / 透過杜邦線連接麵包板正極（+）

#### 3.3 電源配置

ESP32 透過 USB 傳輸線供電，將 3.3V 與 GND
分別連接至麵包板的正極與負極電源排，提供 DHT11 與蜂鳴器所需的電源。


## 4. 系統架構圖與裝置爆炸圖

### 4.1 系統架構圖

![系統架構圖](docs/architecture.png)

圖 1：智慧宿舍高溫監測與冷氣開啟提醒系統

系統資料流程：

1. DHT11 偵測宿舍內的溫度及濕度
2. ESP32 讀取感測資料並判斷溫度是否超過 30°C
3. 若超過設定門檻，蜂鳴器發出警報，提醒住宿學生考慮開啟冷氣
4. 無論是否觸發警報，ESP32 均透過 Wi-Fi將感測資料發布至 MQTT Broker
5. Python 訂閱 MQTT 資料，進行統計及 CSV 資料紀錄
6. Node-RED 訂閱 MQTT 資料，透過 Dashboard 即時顯示溫度及濕度

### 4.2 裝置爆炸圖

![裝置爆炸圖](docs/exploded_view.png)

圖 2：智慧宿舍高溫監測裝置爆炸圖

本裝置由 ESP32、DHT11 溫濕度感測器、藍色 PCB 三腳位蜂鳴器模組、上拉電阻、麵包板、9 條杜邦線及 USB 傳輸線組成 ESP32 透過USB 傳輸線供電，並將 3.3V 與 GND 分別連接至麵包板正負極DHT11 的 DATA 連接 GPIO 4，蜂鳴器的 I/O 連接 GPIO 13 DHT11 與蜂鳴器共用 3.3V 電源及 GND，上拉電阻連接於 DHT11 DATA 與麵包板正極之間，以維持資料訊號穩定

## 5. MQTT Topic 規劃表

### 5.1 MQTT 連線設定

MQTT Broker / mqtt.clearsky.idv.tw

Port / 1883

Student ID / D1587725

INTERVAL / 10 秒

Keepalive / 60 秒

資料格式 / JSON

### 5.2 Topic 規劃

Topic / 發布端 / 訂閱端 / QoS / Retain / 功能

D1587725/aita/esp32/dht11 / ESP32 / Python、Node-RED / 0 / False / 傳送溫濕度資料

D1587725/aita/esp32/cmd / Node-RED / ESP32 / 1 / False / 蜂鳴器控制指令

## 6. 安裝與執行步驟

### 6.1 開發環境

Visual Studio Code / 電腦端 Python 程式開發

Thonny / ESP32 MicroPython 程式開發及上傳

Python / 感測資料處理、統計及紀錄

MicroPython / ESP32 硬體控制

uv / Python 虛擬環境及套件管理

MQTT / 物聯網資料傳輸

Node-RED / 資料處理及視覺化顯示

### 6.2 ESP32 端設定

1. 使用 USB 傳輸線將 ESP32 連接至電腦。
2. 依照第三章的硬體接線表完成元件配置。
3. 開啟 Thonny 並選擇 MicroPython (ESP32)。
4. 選擇 ESP32 對應的 COM 連接埠。
5. 確認 ESP32 已安裝 umqtt.simple 函式庫。
6. 參考 wifi_config.example.py 建立 wifi_config.py。
7. 填入 Wi-Fi 名稱、密碼及 MQTT 帳號資訊。
8. 將 main.py 與 wifi_config.py 上傳至 ESP32。
9. 執行程式並確認感測資料及 MQTT 連線狀態。

### 6.3 Python 電腦端設定

1. 使用 Visual Studio Code 開啟專題資料夾。
2. 開啟 PowerShell 終端機。
3. 進入 src 資料夾。

    cd src

4. 安裝專題所需套件。

    uv sync

5. 執行 Python 主程式。

    uv run main.py

6. 接收 MQTT 溫濕度資料並進行統計及 CSV 紀錄。

### 6.4 Node-RED 設定

1. 開啟 PowerShell。
2. 輸入以下指令啟動 Node-RED。

    node-red

3. 開啟瀏覽器並進入：

    http://localhost:1880

4. 選擇右上角選單中的 Import。
5. 匯入 node-red/flow.json。
6. 設定 MQTT Broker 連線資訊。
7. 確認 MQTT Topic 與第五章的規劃一致。
8. 按下 Deploy 部署流程。
9. 開啟 Dashboard 查看即時溫濕度資料。

### 6.5 系統功能確認

1. 確認 ESP32 能正常讀取溫度及濕度。
2. 確認每隔 10 秒發布一次 MQTT 資料。
3. 確認溫度超過 30°C 時觸發蜂鳴器警報。
4. 確認 Python 能接收及記錄感測資料。
5. 確認 Node-RED Dashboard 能即時更新數據。
6. 確認 MQTT 控制指令能正常傳送及接收。

### 6.6 資訊安全

Wi-Fi 密碼及 MQTT 帳號密碼儲存於個人設定檔，
不將實際連線密碼上傳至 GitHub。

使用 .gitignore 排除 wifi_config.py，
並提供 wifi_config.example.py 作為設定範例。


## 7. 已知問題與未來改進

### 7.1 已知問題

- DHT11 感測器的測量精度有限，溫度及濕度數據可能存在誤差
- ESP32 曾在啟動 Wi-Fi 時發生 USB 通訊中斷和Wi-Fi 內部狀態異常
- MQTT 資料每 10 秒更新一次，因此即時監測及遠端控制可能存在短暫延遲
- 當網路連線中斷時，Node-RED 無法即時接收最新的溫濕度資料
- 系統目前僅提供高溫提醒功能，無法直接控制冷氣開關

### 7.2 未來改進

- 使用精度較高的 DHT22 感測器，提高溫濕度測量的準確性。
- 加強 Wi-Fi 與 MQTT 的斷線重連機制，提高系統運作穩定性。
- 新增可自訂的溫度警報門檻，讓使用者依照實際需求調整。
- 增加長期溫濕度資料統計，分析宿舍不同時段的溫度變化。
- 新增手機通知功能，讓使用者不在宿舍時也能接收高溫提醒。
- 設計裝置外殼，改善線路整理、元件固定及整體外觀。

## 8. 參考資料與 AI 使用聲明

### 8.1 參考資料

- 逢甲大學程式設計課程講義與教師提供之 ESP32、MQTT 及 Node-RED 範例程式。
- Python 官方文件：https://docs.python.org/3/
- MicroPython 官方文件：https://docs.micropython.org/
- Node-RED 官方文件：https://nodered.org/docs/
- MQTT 官方網站：https://mqtt.org/
- uv 官方文件：https://docs.astral.sh/uv/

### 8.2 AI 使用聲明

本專題於開發過程中使用 OpenAI ChatGPT 作為輔助學習及開發工具，主要協助項目如下：

- 專題構想、使用情境及系統功能規劃
- ESP32 感測器與蜂鳴器控制程式撰寫及除錯
- Wi-Fi 與 MQTT 通訊程式設計及連線問題分析
- Node-RED Dashboard 介面設計與流程檔案生成
- 系統架構圖、裝置爆炸圖及 README 文件整理

本人負責專題主題選擇、硬體接線、程式參數設定、程式上傳、實際裝置操作及系統連線測試，並依照實際測試結果調整程式與設定。
AI 生成的內容作為開發與學習之輔助，系統功能以實際操作及測試結果為準。
