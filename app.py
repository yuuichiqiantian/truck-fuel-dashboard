import streamlit as st
import csv
import os
from datetime import date

# 1. ブラウザ画面のタイトル設定
st.title("🚛 トラック日報入力 ＆ 燃費集計ダッシュボード")
st.write("走行距離と給油量を入力すると、CSVに保存されグラフが自動更新されます。")

CSV_FILE = "daily_records.csv"

# 2. 左側のサイドバーに「入力フォーム」を作る
st.sidebar.header("📝 新規日報の登録")

with st.sidebar.form("input_form", clear_on_submit=True):
    truck_id = st.selectbox("車両番号", ["101号車", "102号車", "103号車"])
    # 今日の日付を自動でセット（カレンダーから変更も可能）
    record_date = st.date_input("運行日", value=date.today())
    distance = st.number_input("走行距離 (km)", min_value=0.0, step=10.0, value=300.0)
    fuel = st.number_input("給油量 (L)", min_value=0.0, step=5.0, value=75.0)
    price = st.number_input("軽油単価 (円/L)", min_value=0, step=1, value=150)
    
    submitted = st.form_submit_button("データを登録する")

    # 登録ボタンが押されたときの処理（CSVの末尾に1行追記）
    if submitted:
        if distance > 0 and fuel > 0:
            with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([truck_id, record_date.strftime("%Y-%m-%d"), distance, fuel, price])
            st.sidebar.success(f"{record_date} / {truck_id}（{distance}km / {fuel}L）を登録しました！")
        else:
            st.sidebar.error("距離と給油量は0より大きい数字を入れてください。")

# 3. CSVを読み込んで号車別に集計 ＆ 履歴一覧を作る
st.subheader("📊 車両別の累計データ ＆ 平均燃費")

if os.path.exists(CSV_FILE):
    summary = {}
    history_rows = []

    with open(CSV_FILE, mode="r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader, None)  # 1行目（見出し）をスキップ
        for row in reader:
            if len(row) < 4:
                continue
            try:
                car = row[0].strip()
                day_or_date = row[1].strip()
                nums = []
                for item in row[1:]:
                    try:
                        nums.append(float(item))
                    except ValueError:
                        continue
                
                if len(nums) < 2:
                    continue

                dist = nums[0]
                liters = nums[1]
                unit_price = nums[2] if len(nums) >= 3 else 150.0

                if dist <= 0 or liters <= 0:
                    continue

                # 号車別の集計
                if car not in summary:
                    summary[car] = {"dist": 0.0, "fuel": 0.0, "cost": 0.0}
                summary[car]["dist"] += dist
                summary[car]["fuel"] += liters
                summary[car]["cost"] += liters * unit_price

                # 履歴一覧用のデータ保存
                history_rows.append({
                    "車両": car,
                    "日付 / 曜日": day_or_date,
                    "距離 (km)": f"{dist:,.1f}",
                    "給油量 (L)": f"{liters:,.1f}",
                    "単価 (円)": int(unit_price),
                    "燃費 (km/L)": round(dist / liters, 2)
                })
            except (ValueError, IndexError):
                continue

    if summary:
        table_data = []
        chart_data = {}
        for car, data in summary.items():
            avg_mpg = round(data["dist"] / data["fuel"], 2)
            table_data.append({
                "車両": car,
                "累計距離 (km)": f"{data['dist']:,.1f}",
                "累計給油 (L)": f"{data['fuel']:,.1f}",
                "累計燃料代 (円)": f"{int(data['cost']):,}",
                "平均燃費 (km/L)": avg_mpg
            })
            chart_data[car] = avg_mpg

        # 累計表と棒グラフの表示
        st.table(table_data)
        st.subheader("📈 車両別 平均燃費グラフ (km/L)")
        st.bar_chart(chart_data)

        # 下部に登録履歴の一覧（新しい順）を表示
        st.subheader("📋 日報の登録履歴（新しい順）")
        st.table(list(reversed(history_rows)))
    else:
        st.warning("有効なデータが見つかりませんでした。")
else:
    st.error(f"{CSV_FILE} が見つかりません。")