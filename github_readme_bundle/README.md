# SMA患者 SMN2 拷貝數與壽命關係分析 (SMA SMN2 Copy Number vs. Lifespan Analysis)

本專案透過 Python 資料分析與視覺化工具，探討脊髓性肌肉萎縮症（Spinal Muscular Atrophy, SMA）患者的 **SMN2 基因拷貝數** 與 **臨床分型、發病時間、自然病程壽命及早期用藥後預期壽命** 之間的關聯性。

---

## 📊 分析圖表：SMN2 拷貝數與自然病程中位數壽命關係圖

下圖為使用 `seaborn.regplot` 繪製之線性回歸擬合圖，呈現 SMN2 拷貝數與自然病程中位數壽命（年）的正相關趨勢：

![SMA患者 SMN2 拷貝數 與 壽命長度 關係圖](image/smn2_lifespan_regression.png)

---

## 📋 臨床數據摘要表

| SMN2 拷貝數 | 常見臨床分型 | 典型發病時間 | 自然病程中位數壽命 (年) | 自然病程 2 歲存活率 (%) | 自然病程 20 歲存活率 (%) | 早期用藥後預期壽命 (年) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1.0 | 第 0 型 (最重度) | 胎兒期 (出生前) | 0.25 | 0.01 | 0.00 | 15.0 |
| 2.0 | 第 1 型 (重度) | 出生後 0–6 個月 | 1.20 | 0.08 | 0.00 | 65.0 |
| 3.0 | 第 2 型 (中度) | 出生後 6–18 個月 | 35.00 | 0.98 | 0.75 | 78.0 |
| 4.0 | 第 3 / 4 型 (輕度) | 18 個月後至成年 | 78.00 | 1.00 | 0.99 | 80.0 |

---

## 💻 程式碼實作 (Google Colab / Python)

### 1. 資料前處理與線性回歸圖繪製

此步驟自動下載思源黑體 (`NotoSansCJKtc`) 以支援圖表中文字型顯示，讀取 Excel 數據並繪製線性擬合關係圖：

```python
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm
import os

# 下載並設定中文字型 (思源黑體)
font_url = 'https://github.com/googlefonts/noto-cjk/raw/main/Sans/OTF/TraditionalChinese/NotoSansCJKtc-Regular.otf'
font_path = 'NotoSansCJKtc-Regular.otf'

if not os.path.exists(font_path):
    import urllib.request
    print("正在下載中文字型...")
    urllib.request.urlretrieve(font_url, font_path)
    print("字型下載完成！")

# 註冊並套用字型
fe = fm.FontEntry(fname=font_path, name='NotoSansCJKtc')
fm.fontManager.ttflist.insert(0, fe)
plt.rcParams['font.family'] = fe.name
plt.rcParams['axes.unicode_minus'] = False

# 讀取 Excel 檔案，指定 header=3
file_path = '/content/SMA患者_SMN2拷貝數與壽命關係分析.xlsx'
df = pd.read_excel(file_path, header=3)

# 排除含有 NaN 的無效列並轉為數值
df['SMN2 拷貝數'] = pd.to_numeric(df['SMN2 拷貝數'], errors='coerce')
df['自然病程中位數壽命 (年)'] = pd.to_numeric(df['自然病程中位數壽命 (年)'], errors='coerce')
data_clean = df.dropna(subset=['SMN2 拷貝數', '自然病程中位數壽命 (年)'])

# 建立圖表
plt.figure(figsize=(8, 6))

# 繪製線性關係圖
x_col = 'SMN2 拷貝數'
y_col = '自然病程中位數壽命 (年)'

sns.regplot(data=data_clean, x=x_col, y=y_col, scatter_kws={'s': 80, 'alpha': 0.8}, line_kws={'color': 'red', 'label': '線性擬合線'})

plt.title('SMA患者 SMN2 拷貝數 與 壽命長度 關係圖', fontsize=14)
plt.xlabel('SMN2 拷貝數', fontsize=12)
plt.ylabel('自然病程中位數壽命 (年)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend()

# 顯示圖表
plt.show()
```

### 2. 互動式數據表格整理與呈現

過濾掉空白欄位及「里程碑」相關欄位後，於 Google Colab 環境中啟用互動式表格呈現摘要數據：

```python
# 啟用 Colab 的互動式表格功能
from google.colab import data_table

# 設定互動表格的顯示參數
data_table.enable_dataframe_formatter()

# 整理欲呈現的欄位，去除全空欄位以保持簡潔
table_df = data_clean.dropna(axis=1, how='all')

# 過濾掉包含「運動里程碑」或「里程碑」相關的欄位
cols_to_keep = [col for col in table_df.columns if '里程碑' not in col]
table_df_filtered = table_df[cols_to_keep]

# 呈現表格
display(table_df_filtered)
```

---

## 📁 專案目錄結構

```text
.
├── README.md
└── image/
    └── smn2_lifespan_regression.png
```
