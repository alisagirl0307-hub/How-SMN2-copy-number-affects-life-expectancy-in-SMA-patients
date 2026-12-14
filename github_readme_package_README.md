# SMA 患者 SMN2 拷貝數與壽命關係分析 (SMA SMN2 Copy Number vs. Lifespan Analysis)

本專案透過 Python 資料分析與視覺化工具，探討脊髓性肌肉萎縮症（Spinal Muscular Atrophy, SMA）患者的 **SMN2 基因拷貝數** 與 **臨床分型、發病時間、自然病程壽命及早期用藥後預期壽命** 之間的關聯性。

---

## 📊 分析圖表：SMN2 拷貝數與自然病程中位數壽命關係圖

下圖為使用 `seaborn.regplot` 繪製之線性回歸擬合圖，呈現 SMN2 拷貝數與自然病程中位數壽命（年）的正相關趨勢（整體線性擬合式為 $\hat{y} = -38.15 + 26.71x$，$R^2 = 0.8835$；實務解讀時亦需留意低拷貝數與高拷貝數端的非線性與天花板效應）：

<img width="2369" height="1771" alt="smn2_lifespan_regression" src="https://github.com/user-attachments/assets/c53fae41-bfa1-4b23-8163-3062edaeb61f" />

![SMA 患者 SMN2 拷貝數 與 自然病程中位數壽命 關係圖]

---

## 📋 臨床數據摘要表

| SMN2 拷貝數 | 常見臨床分型 | 典型發病時間 | 自然病程中位數壽命 (年) | 自然病程 2 歲存活率 (%) | 自然病程 20 歲存活率 (%) | 早期用藥後預期壽命 (年) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1.0 | 第 0 型 (最重度) | 胎兒期 (出生前) | 0.25 | 1.0% | 0.0% | 15.0 |
| 2.0 | 第 1 型 (重度) | 出生後 0–6 個月 | 1.20 | 8.0% | 0.0% | 65.0 |
| 3.0 | 第 2 型 (中度) | 出生後 6–18 個月 | 35.00 | 98.0% | 75.0% | 78.0 |
| 4.0 | 第 3 / 4 型 (輕度) | 18 個月後至成年 | 78.00 | 100.0% | 99.0% | 80.0 |

> **說明與限制**：存活率數值已統一為百分比（`0.0%`～`100.0%`）以配合欄位單位標示；此摘要表為依臨床分型彙整之代表性參考值，且「自然病程中位數壽命」與「早期用藥後預期壽命」在統計定義與介入條件上有所不同，分析時不宜直接將分組彙整值視為大樣本逐筆病患資料。

---

## 💻 程式碼實作 (Google Colab / Python)

以下腳本整合中文字型自動設定與安全降級、存活率百分比單位檢查、線性回歸指標輸出（斜率、截距、$R^2$、$p$ 值）、圖表存檔至 `image/smn2_lifespan_regression.png`，以及跨環境相容的表格呈現：

```python
import os
import urllib.request
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns
from scipy import stats


def configure_chinese_font(
    font_path: str = "NotoSansCJKtc-Regular.otf",
    font_url: str = (
        "[https://github.com/googlefonts/noto-cjk/raw/main/](https://github.com/googlefonts/noto-cjk/raw/main/)"
        "Sans/OTF/TraditionalChinese/NotoSansCJKtc-Regular.otf"
    ),
) -> None:
    """下載思源黑體並設定字型；若網路或字型失敗則安全降級至系統預設字型。"""
    font_loaded = False

    if not os.path.exists(font_path):
        try:
            print("正在下載中文字型...")
            urllib.request.urlretrieve(font_url, font_path)
            print("字型下載完成！")
        except Exception as exc:
            print(f"[警告] 字型下載失敗（{exc}），將改用本機或系統備援字型。")

    if os.path.exists(font_path):
        try:
            fe = fm.FontEntry(fname=font_path, name="NotoSansCJKtc")
            fm.fontManager.ttflist.insert(0, fe)
            plt.rcParams["font.family"] = fe.name
            font_loaded = True
        except Exception as exc:
            print(f"[警告] 註冊字型失敗（{exc}），改用系統備援字型。")

    if not font_loaded:
        plt.rcParams["font.sans-serif"] = [
            "Microsoft JhengHei",
            "PingFang TC",
            "Noto Sans CJK TC",
            "DejaVu Sans",
        ]

    plt.rcParams["axes.unicode_minus"] = False


def display_table_safely(df_to_show: pd.DataFrame) -> None:
    """於 Google Colab 啟用互動式表格，若在非 Colab 環境則安全降級。"""
    try:
        from google.colab import data_table  # type: ignore

        data_table.enable_dataframe_formatter()
    except ImportError:
        print("[提示] 未偵測到 google.colab.data_table，改以標準 DataFrame 輸出。")

    try:
        from IPython.display import display  # type: ignore

        display(df_to_show)
    except ImportError:
        print(df_to_show.to_string(index=False))


configure_chinese_font()

# 讀取 Excel 檔案，指定 header=3
file_path = "/content/SMA患者_SMN2拷貝數與壽命關係分析.xlsx"
df = pd.read_excel(file_path, header=3)
df.columns = [str(col).strip() for col in df.columns]

x_col = "SMN2 拷貝數"
y_col = "自然病程中位數壽命 (年)"

# 排除含有 NaN 的無效列並轉為數值
df[x_col] = pd.to_numeric(df[x_col], errors="coerce")
df[y_col] = pd.to_numeric(df[y_col], errors="coerce")
data_clean = df.dropna(subset=[x_col, y_col]).copy()

# 若存活率欄位為 0~1 小數，自動換算為 0~100 百分比以符合 (%) 欄位標示
for rate_col in ["自然病程 2 歲存活率 (%)", "自然病程 20 歲存活率 (%)"]:
    if rate_col in data_clean.columns:
        rates = pd.to_numeric(data_clean[rate_col], errors="coerce")
        if rates.dropna().max() <= 1.0:
            rates = rates * 100.0
        data_clean[rate_col] = rates.round(1)

# 計算線性回歸係數與 R^2
x_vals = data_clean[x_col].to_numpy()
y_vals = data_clean[y_col].to_numpy()
slope, intercept, r_value, p_value, std_err = stats.linregress(x_vals, y_vals)
r2 = r_value ** 2

print(f"線性回歸方程式: y = {slope:.4f} * x + {intercept:.4f}")
print(f"斜率 (slope): {slope:.4f}")
print(f"截距 (intercept): {intercept:.4f}")
print(f"決定係數 (R^2): {r2:.4f} (r = {r_value:.4f}, p = {p_value:.4f}, SE = {std_err:.4f})")

# 繪製並儲存圖表至 image/smn2_lifespan_regression.png
os.makedirs("image", exist_ok=True)
output_img_path = "image/smn2_lifespan_regression.png"

plt.figure(figsize=(8, 6))
sns.regplot(
    data=data_clean,
    x=x_col,
    y=y_col,
    scatter_kws={"s": 80, "alpha": 0.8},
    line_kws={
        "color": "red",
        "label": f"線性擬合線: y = {slope:.2f}x {intercept:+.2f} (R²={r2:.4f})",
    },
)
plt.title("SMA 患者 SMN2 拷貝數 與 自然病程中位數壽命 關係圖", fontsize=14)
plt.xlabel(x_col, fontsize=12)
plt.ylabel(y_col, fontsize=12)
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig(output_img_path, dpi=300, bbox_inches="tight")
print(f"圖表已儲存至: {output_img_path}")
plt.show()

# 過濾空白欄位及「里程碑」相關欄位後呈現表格
table_df = data_clean.dropna(axis=1, how="all")
cols_to_keep = [col for col in table_df.columns if "里程碑" not in col]
table_df_filtered = table_df[cols_to_keep]
display_table_safely(table_df_filtered)<img width="2369" height="1771" alt="smn2_lifespan_regression" src="https://github.com/user-attachments/assets/c05c5505-a6b2-413f-b1c1-ad240229772d" />
