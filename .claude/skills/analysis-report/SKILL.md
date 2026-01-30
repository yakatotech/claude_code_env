---
name: analysis-report
description: Analyze data and create reports automatically. Execute analysis, report creation, and Word/Excel output in one workflow
user-invocable: true
---

# Data Analysis Report (Integrated Workflow)

This is an integrated workflow that performs data analysis through report generation in a single execution.

## Processing Flow
1. **Load Data**: Read the specified CSV/Excel file
2. **Run Analysis**: Basic statistics, trend analysis, aggregation
3. **Create Report**: Compile analysis results into report format
4. **File Output**: Export as Word (.docx) or Excel (.xlsx)

## Output Format
If not specified by user, create both:
- `output/[filename]_分析レポート.docx` - Report in Word format
- `output/[filename]_分析データ.xlsx` - Excel with detailed data

## Usage
「data/sales.csvを分析してレポートを作成して」
「顧客データを分析して報告書にまとめて」
