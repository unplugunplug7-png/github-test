# 週報自動化系統

## 每週操作流程

每週一，使用者會說：「幫我產本週週報」或「產出 W25 週報」

### 你要做的事：

1. **確認本週資料檔是否存在**
   - 檔案位置：`weekly-report/data/YYYY-WXX.csv`
   - 若不存在，請告訴使用者：「請把本週數據貼給我，我幫你建立資料檔」

2. **使用者貼上數據後**，將資料整理成 CSV 格式存入 `data/` 資料夾

3. **執行產出腳本**：
   ```bash
   cd weekly-report && python3 generate_report.py
   ```

4. **推送到 GitHub Pages** 讓報表可線上查看：
   ```bash
   cp output/YYYY-WXX.html ../index.html
   git add -A && git commit -m "週報：YYYY-WXX" && git push
   ```

## CSV 格式說明

`data/` 資料夾內的 CSV 檔案格式如下：

```
指標,本週數值,上週數值,目標值,單位
網站訪客數,12450,11200,12000,人
```

- **低值為好**的指標（客訴、時間、錯誤率）：腳本會自動反轉達標判斷
- 欄位名稱不要改動

## 資料夾結構

```
weekly-report/
├── generate_report.py   # 主腳本
├── templates/
│   └── report_template.html   # 報表版型（可自訂樣式）
├── data/
│   └── YYYY-WXX.csv    # 每週數據（每週新增一個）
└── output/
    └── YYYY-WXX.html   # 產出的報表
```
