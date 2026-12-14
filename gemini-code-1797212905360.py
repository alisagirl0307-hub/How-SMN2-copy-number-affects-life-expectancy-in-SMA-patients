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
        "https://github.com/googlefonts/noto-cjk/raw/main/"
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
plt.title("SMA患者 SMN2 拷貝數 與 自然病程中位數壽命 關係圖", fontsize=14)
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
display_table_safely(table_df_filtered)