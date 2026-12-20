import json
import csv
from datetime import datetime
from getpass import getpass
from pathlib import Path
import paho.mqtt.client as mqtt
from analysis import show_statistics

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
TOPIC = "D1587725/aita/esp32/dht11"

CSV_FILE = Path(__file__).with_name("data.csv")

data = []


def save_data(record):
    """將溫濕度資料寫入 CSV。"""
    new_file = not CSV_FILE.exists()

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if new_file:
            writer.writerow(["time", "temp", "hum"])

        writer.writerow([
            record["time"],
            record["temp"],
            record["hum"]
        ])


def on_connect(client, userdata, flags, reason_code, properties):
    """連接成功後訂閱 MQTT 主題。"""
    if reason_code == 0:
        print("MQTT 連線成功")
        client.subscribe(TOPIC)
    else:
        print("連線失敗：", reason_code)


def on_message(client, userdata, msg):
    """接收並處理溫濕度資料。"""
    try:
        payload = json.loads(msg.payload.decode())

        record = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "temp": float(payload["temp"]),
            "hum": float(payload["hum"])
        }

        save_data(record)
        data.append(record)

        print("溫度：{:.1f} C".format(record["temp"]))
        print("濕度：{:.1f} %".format(record["hum"]))
        print("已接收 {} 筆資料".format(len(data)))
        print("--------------------")

    except (ValueError, KeyError, TypeError, OSError) as e:
        print("資料處理錯誤：", e)


def main():
    """執行 MQTT 資料接收及統計。"""
    while True:
        try:
            count = int(input("請輸入要接收的資料筆數（1~100）："))

            if 1 <= count <= 100:
                break

            print("請輸入 1~100 之間的整數")

        except ValueError:
            print("請輸入整數")

    username = input("MQTT 帳號：")
    password = getpass("MQTT 密碼：")

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="D1587725-desktop"
    )

    client.username_pw_set(username, password)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)

        while len(data) < count:
            result = client.loop(timeout=1.0)

            if result != mqtt.MQTT_ERR_SUCCESS:
                print("MQTT 通訊中斷")
                break

    except OSError as e:
        print("連線錯誤：", e)

    except KeyboardInterrupt:
        print("停止接收資料")

    finally:
        client.disconnect()
        print("\n===== 溫度統計結果 =====")
        show_statistics(data)


if __name__ == "__main__":
    main()