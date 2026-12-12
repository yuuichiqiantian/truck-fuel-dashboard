import csv
import matplotlib.pyplot as plt

# 日本語が文字化けしないようにWindows標準のフォントを指定
plt.rcParams["font.sans-serif"] = "Yu Gothic"

trucks = []       # 号車名を入れるリスト（横軸）
efficiencies = [] # 平均燃費を入れるリスト（縦軸）

# さっき作った集計CSVを読み込む
with open("summary_report.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        trucks.append(row["号車"])
        efficiencies.append(float(row["平均燃費(km/L)"]))

# 棒グラフを作る（横軸：号車、縦軸：平均燃費）
plt.bar(trucks, efficiencies, color=["steelblue", "orange"])

# グラフのタイトルと軸のラベルをつける
plt.title("車両別 平均燃費レポート")
plt.xlabel("号車")
plt.ylabel("平均燃費 (km/L)")
plt.ylim(0, 6) # 縦軸の目盛りを 0〜6 km/L に設定

# 棒グラフの上に数字（例: 3.75）を印字する
for i, val in enumerate(efficiencies):
    plt.text(i, val + 0.15, f"{val:.2f}", ha="center", fontweight="bold")

# 画像ファイルとして保存する
plt.savefig("fuel_chart.png")
print("グラフ画像 'fuel_chart.png' の作成が完了しました！")

plt.show()