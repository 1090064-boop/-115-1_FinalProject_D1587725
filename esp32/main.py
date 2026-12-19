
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
