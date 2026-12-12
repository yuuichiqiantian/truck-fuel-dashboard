import csv

def calculate_fuel_efficiency(
    distance,
    fuel,
    price=150
):
    result = distance / fuel
    cost = fuel * price
    return result, cost

# 【新登場】号車ごとの専用ボックスを入れる「大きな辞書」
truck_summary = {}

with open("daily_records.csv", "r", encoding="utf-8") as csv_file:
    reader = csv.DictReader(csv_file)

    with open("report.txt", "w", encoding="utf-8") as out_file:
        out_file.write("=== 車両別 運行実績レポート ===\n\n")
        out_file.write("--- 日別明細 ---\n")

        for row in reader:
            truck = row["truck_id"]   # 号車名を取り出す（例: "101号車"）
            day = row["day"]

            try:
                dist = float(row["distance"])
                fuel = float(row["fuel"])
                efficiency, cost = calculate_fuel_efficiency(dist, fuel)
            except (ValueError, ZeroDivisionError):
                msg = f"[{truck} / {day}] 【スキップ】データ不備または給油0"
                print(msg)
                out_file.write(msg + "\n")
                continue

            # もし初めての号車なら、その号車用の「空の箱」を新しく作る
            if truck not in truck_summary:
                truck_summary[truck] = {
                    "dist": 0,
                    "fuel": 0,
                    "cost": 0
                }

            # 該当する号車の箱にだけ数字を足し込む
            truck_summary[truck]["dist"] += dist
            truck_summary[truck]["fuel"] += fuel
            truck_summary[truck]["cost"] += cost

            line = f"[{truck} / {day}] 燃費: {efficiency:.2f} km/L | 燃料代: {cost:,.0f}円"
            print(line)
            out_file.write(line + "\n")

        # --- 号車ごとの集計結果を出力 ---
        out_file.write("\n" + "_" * 40 + "\n")
        out_file.write("--- 車両別 合計・平均燃費 ---\n")

        with open("summary_report.csv", "w",encoding="utf-8",newline="") as summary_file:
            writer = csv.writer(summary_file)
            writer.writerow(["号車", "総走行距離(km)", "総給油量(L)", "総燃料代(円)", "平均燃費(km/L)"])

        # 作った号車ボックスを1台ずつ取り出して計算
            for truck, data in truck_summary.items():
                avg_eff = data["dist"] / data["fuel"]
                summary_line = (
                f"■ {truck} | "
                f"距離: {data['dist']:,.1f} Km | "
                f"給油: {data['fuel']:,.1f} L | "
                f"燃料代: {data['cost']:,.0f} 円 | "
                f"平均燃費: {avg_eff:.2f} Km/L"
                )
                print("\n" + summary_line)
                out_file.write(summary_line + "\n")

                writer.writerow([
                    truck,
                    round(data["dist"], 1),
                    round(data["fuel"], 1),
                    round(data["cost"]),
                    round(avg_eff, 2)
                ])

print("\nレポート (report.txt)と集計CSV (summary_report.csv)の出力が完了しました")