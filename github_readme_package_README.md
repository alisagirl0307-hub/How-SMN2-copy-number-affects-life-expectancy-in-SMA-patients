# SMA 患者 SMN2 拷貝數與壽命關係分析 (SMA Patient SMN2 Copy Number vs. Lifespan Analysis)

本專案透過 Python 資料視覺化工具（`pandas`、`matplotlib`、`seaborn`），分析脊髓性肌肉萎縮症（SMA）患者的 **SMN2 拷貝數** 與 **自然病程中位數壽命（年）** 之間的線性相關性。

---

## 📊 分析結果圖表

![SMA患者 SMN2 拷貝數 與 壽命長度 關係圖](./image/smn2_copy_number_vs_lifespan.png)

---

## 💻 程式碼說明與實作

### 1. 環境設定與中文字型配置
為了確保圖表中的繁體中文標題與座標軸標籤正常顯示，程式會自動下載並註冊思源黑體（`NotoSansCJKtc-Regular.otf`）。

### 2. 資料讀取與清理
- 讀取來源檔案 `/content/SMA患者_SMN2拷貝數與壽命關係分析.xlsx`（指定標題列為第 4 列，即 `header=3`）。
- 將 `SMN2 拷貝數` 與 `自然病程中位數壽命 (年)` 轉換為數值型態，並排除含有缺失值（`NaN`）的無效資料列。

### 3. 線性迴歸繪圖
使用 `seaborn.regplot` 繪製散佈圖與線性擬合線，觀察兩變數間的趨勢關係。

### 完整程式碼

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

---

## 🛠️ 執行環境與套件需求

- **Python 3**
- `pandas`
- `matplotlib`
- `seaborn`
- `openpyxl`（用於讀取 `.xlsx` 檔案）
