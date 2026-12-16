# -*- coding: utf-8 -*-
"""Clean the Taobao/Tmall LEGO datasets and write them to MySQL."""
from pathlib import Path
import os
import re

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def clean_taobao(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.drop_duplicates().reset_index(drop=True)

    # ['867人付款'] / ['6500+人付款'] -> numeric
    df["purchase_num"] = pd.to_numeric(
        df["purchase_num"].astype(str).str.extract(r"(\d+)", expand=False),
        errors="coerce",
    ).astype("Int64")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    parts = df["location"].astype(str).str.strip().str.split(n=1, expand=True)
    df["province"] = parts[0]
    df["city"] = parts[1] if parts.shape[1] > 1 else "未知"

    df["is_official"] = df["shop_name"].eq("乐高官方旗舰店")
    df["is_compatible"] = df["goods_name"].str.contains("兼容", na=False)
    df["shop_type"] = np.select(
        [df["is_official"], df["is_compatible"]],
        ["官方旗舰店", "兼容乐高"],
        default="第三方店铺",
    )
    df["sales_est"] = df["price"] * df["purchase_num"].astype("float64")
    return df


def clean_tmall(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.drop_duplicates().reset_index(drop=True)

    # "199.00-999.00" -> price_min / price_max / midpoint price
    nums = df["price"].astype(str).str.findall(r"\d+(?:\.\d+)?")
    df["price_min"] = nums.apply(lambda xs: float(xs[0]) if isinstance(xs, list) and xs else np.nan)
    df["price_max"] = nums.apply(
        lambda xs: float(xs[1]) if isinstance(xs, list) and len(xs) > 1
        else (float(xs[0]) if isinstance(xs, list) and xs else np.nan)
    )
    df["price"] = (df["price_min"] + df["price_max"]) / 2

    df["sales_num"] = pd.to_numeric(
        df["sales_num"].astype(str).replace("无", np.nan), errors="coerce"
    )
    df["comment_num"] = pd.to_numeric(df["comment_num"], errors="coerce")

    age_nums = df["age_range"].astype(str).str.findall(r"\d+(?:\.\d+)?")
    df["age_min"] = age_nums.apply(lambda xs: float(xs[0]) if isinstance(xs, list) and xs else np.nan)
    df["age_max"] = age_nums.apply(
        lambda xs: float(xs[1]) if isinstance(xs, list) and len(xs) > 1 else np.nan
    )

    def age_group(age):
        if pd.isna(age):
            return "未知"
        if age <= 4:
            return "0-4岁"
        if age <= 7:
            return "5-7岁"
        if age <= 11:
            return "8-11岁"
        if age <= 15:
            return "12-15岁"
        return "16+岁"

    df["age_group"] = df["age_min"].apply(age_group)
    return df


def main():
    taobao = clean_taobao(DATA_DIR / "乐高淘宝数据.csv")
    tmall = clean_tmall(DATA_DIR / "天猫乐高旗舰店数据.csv")

    print("Taobao rows after exact dedupe:", len(taobao))
    print("Tmall rows after exact dedupe:", len(tmall))
    print("Taobao official/compatible/other:")
    print(taobao["shop_type"].value_counts().to_string())
    print("Tmall age group:")
    print(tmall["age_group"].value_counts(dropna=False).to_string())

    # Local CSV snapshots for inspection.
    taobao.to_csv(BASE_DIR / "lego_taobao_clean.csv", index=False, encoding="utf-8-sig")
    tmall.to_csv(BASE_DIR / "lego_tmall_clean.csv", index=False, encoding="utf-8-sig")

    # MySQL write: install pandas/sqlalchemy/mysql-connector-python/python-dotenv.
    from dotenv import load_dotenv
    from sqlalchemy import create_engine

    load_dotenv(str(BASE_DIR / ".env"))
    engine = create_engine(
        f"mysql+mysqlconnector://{os.getenv('MYSQL_USER')}:"
        f"{os.getenv('MYSQL_PASSWORD')}@{os.getenv('MYSQL_HOST')}/"
        f"{os.getenv('MYSQL_DATABASE')}"
    )
    taobao.to_sql("lego_taobao_clean", engine, if_exists="replace", index=False, chunksize=1000)
    tmall.to_sql("lego_tmall_clean", engine, if_exists="replace", index=False, chunksize=1000)
    print("Saved to MySQL tables lego_taobao_clean and lego_tmall_clean.")


if __name__ == "__main__":
    main()
