import pandas as pd
import numpy as np

# データ読み込み
df = pd.read_csv(r'C:\Users\dezoo\claude_code_env\data\製造データ_202601.csv')

# 不良率を数値に変換
df['不良率_num'] = df['不良率'].str.replace('%', '').astype(float)

print("=" * 60)
print("製造データ分析レポート（2026年1月）")
print("=" * 60)

# 1. 全体サマリー
print("\n【1. 全体サマリー】")
total_production = df['生産数'].sum()
total_good = df['良品数'].sum()
total_defect = df['不良数'].sum()
overall_defect_rate = (total_defect / total_production) * 100
total_hours = df['稼働時間'].sum()

print(f"総生産数: {total_production:,}個")
print(f"良品数: {total_good:,}個")
print(f"不良数: {total_defect:,}個")
print(f"全体不良率: {overall_defect_rate:.2f}%")
print(f"総稼働時間: {total_hours:.1f}時間")
print(f"時間あたり生産性: {total_production/total_hours:.1f}個/時間")

# 2. 製品別分析
print("\n【2. 製品別分析】")
product_stats = df.groupby('製品名').agg({
    '生産数': 'sum',
    '良品数': 'sum',
    '不良数': 'sum',
    '不良率_num': 'mean'
}).round(2)
product_stats['不良率(実績)'] = (product_stats['不良数'] / product_stats['生産数'] * 100).round(2)
print(product_stats.to_string())

# 3. ライン別分析
print("\n【3. ライン別分析】")
line_stats = df.groupby('製造ライン').agg({
    '生産数': 'sum',
    '不良数': 'sum',
    '不良率_num': 'mean',
    '稼働時間': 'sum'
}).round(2)
line_stats['不良率(実績)'] = (line_stats['不良数'] / line_stats['生産数'] * 100).round(2)
line_stats['生産性(個/時)'] = (line_stats['生産数'] / line_stats['稼働時間']).round(1)
print(line_stats.to_string())

# 4. 担当者別分析
print("\n【4. 担当者別分析】")
worker_stats = df.groupby('担当者').agg({
    '生産数': 'sum',
    '不良数': 'sum',
    '不良率_num': 'mean'
}).round(2)
worker_stats['不良率(実績)'] = (worker_stats['不良数'] / worker_stats['生産数'] * 100).round(2)
worker_stats['担当日数'] = df.groupby('担当者').size()
worker_stats = worker_stats.sort_values('不良率(実績)')
print(worker_stats.to_string())

# 5. 週別推移
print("\n【5. 週別推移】")
df['製造日'] = pd.to_datetime(df['製造日'])
df['週'] = df['製造日'].dt.isocalendar().week
weekly_stats = df.groupby('週').agg({
    '生産数': 'sum',
    '不良数': 'sum'
})
weekly_stats['不良率'] = (weekly_stats['不良数'] / weekly_stats['生産数'] * 100).round(2)
print(weekly_stats.to_string())

# 6. 問題点・課題
print("\n【6. 要注意事項】")
print("■ ライン2（スマートウォッチB）の不良率が高い（平均2.5%）")
print("■ 田村担当時の不良率が他担当者より高い（研修中のため）")
print("■ 設備トラブル・材料不良による品質低下が散見")

# 備考があるレコード
print("\n【7. トラブル記録】")
trouble_records = df[df['備考'].notna() & (df['備考'] != '')]
for _, row in trouble_records.iterrows():
    print(f"  {row['製造日'].strftime('%m/%d')} {row['製造ライン']}: {row['備考']} (不良率{row['不良率']})")

print("\n" + "=" * 60)
