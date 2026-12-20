
def recursive_sum(data, index=0):
    """使用遞迴計算溫度總和。"""
    if index == len(data):
        return 0

    return data[index]["temp"] + recursive_sum(data, index + 1)


def calculate_average(data):
    """計算平均溫度。"""
    if len(data) == 0:
        return 0

    return recursive_sum(data) / len(data)


def show_statistics(data):
    """顯示溫度統計結果。"""
    if len(data) == 0:
        print("目前沒有資料")
        return

    temperatures = []

    for item in data:
        temperatures.append(item["temp"])

    print("資料筆數：", len(data))
    print("最高溫度：{:.1f} C".format(max(temperatures)))
    print("最低溫度：{:.1f} C".format(min(temperatures)))
    print("平均溫度：{:.1f} C".format(calculate_average(data)))


if __name__ == "__main__":
    data = [
        {"temp": 28, "hum": 60},
        {"temp": 31, "hum": 65},
        {"temp": 34, "hum": 70}
    ]

    show_statistics(data)