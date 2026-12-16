# -*- coding: utf-8 -*-
"""Streamlit dashboard for the Taobao/Tmall LEGO sales analysis."""
from pathlib import Path
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

BASE = Path(__file__).resolve().parent
load_dotenv(str(BASE / ".env"))

database_url = os.getenv("DATABASE_URL")
if not database_url:
    database_url = (
        f"mysql+mysqlconnector://{os.getenv('MYSQL_USER')}:"
        f"{os.getenv('MYSQL_PASSWORD')}@{os.getenv('MYSQL_HOST')}/"
        f"{os.getenv('MYSQL_DATABASE')}"
    )
engine = create_engine(database_url)

st.set_page_config(page_title="淘宝/天猫乐高销售分析", layout="wide")


@st.cache_data(ttl="30m")
def run_sql(file_name: str) -> pd.DataFrame:
    sql = (BASE / "sql" / file_name).read_text(encoding="utf-8")
    return pd.read_sql(sql, engine)


def horizontal_bar(df: pd.DataFrame, category: str, value: str, alt: str, height: int = 300):
    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis"},
            "grid": {"left": 150, "right": 24, "top": 16, "bottom": 24, "containLabel": True},
            "xAxis": {"type": "value"},
            "yAxis": {"type": "category", "inverse": True},
            "dataset": {"source": df[[category, value]]},
            "series": [{"type": "bar", "encode": {"x": value, "y": category}}],
        },
        height=height,
        alt=alt,
    )


def vertical_bar(df: pd.DataFrame, category: str, value: str, alt: str, height: int = 300):
    st.echarts_chart(
        {
            "tooltip": {"trigger": "axis"},
            "grid": {"left": 60, "right": 24, "top": 20, "bottom": 72, "containLabel": True},
            "xAxis": {"type": "category", "axisLabel": {"rotate": 20}},
            "yAxis": {"type": "value"},
            "dataset": {"source": df[[category, value]]},
            "series": [{"type": "bar", "encode": {"x": category, "y": value}}],
        },
        height=height,
        alt=alt,
    )


shop_type = run_sql("01_shop_type.sql")
top_shops = run_sql("02_top_shops.sql")
price_bands = run_sql("03_price_bands.sql")
provinces = run_sql("04_provinces.sql")
tmall_age = run_sql("05_tmall_age.sql")
tmall_top = run_sql("06_tmall_top_products.sql")

st.title("淘宝/天猫乐高销售分析")
st.caption(
    "数据来源：淘宝/天猫公开数据集；估算销售额 = price × 付款人数，不是真实营收；"
    "location 是店铺/发货地，不是消费者所在地。"
)
st.warning(
    "项目是静态快照（约 2020 年），没有时间字段，因此不做趋势分析；"
    "官方旗舰店、第三方店铺、兼容乐高的价格与估算销售额并列比较。",
    icon=":material/info:",
)

tab1, tab2 = st.tabs(["淘宝渠道", "天猫旗舰店"])

with tab1:
    official = shop_type.loc[shop_type["shop_type"] == "官方旗舰店"].iloc[0]
    compatible = shop_type.loc[shop_type["shop_type"] == "兼容乐高"].iloc[0]
    third = shop_type.loc[shop_type["shop_type"] == "第三方店铺"].iloc[0]

    with st.container(horizontal=True):
        st.metric("估算销售额合计", f"¥{shop_type['est_sales'].sum() / 1e6:.1f}M", border=True)
        st.metric("官方旗舰店占比", f"{official['sales_share_pct']:.1f}%", border=True)
        st.metric("兼容乐高占比", f"{compatible['sales_share_pct']:.1f}%", border=True)

    st.info(
        f"官方旗舰店仅 125 个商品，平均价格 ¥{official['avg_price']:,.0f}，"
        f"贡献 {official['sales_share_pct']:.1f}% 的估算销售额；"
        f"兼容乐高 126 个商品，平均价格 ¥{compatible['avg_price']:,.0f}，"
        f"估算销售额占比 {compatible['sales_share_pct']:.1f}%。",
        title="渠道差异",
    )

    st.subheader("各渠道估算销售额")
    horizontal_bar(shop_type, "shop_type", "est_sales", "第三方、官方旗舰店和兼容乐高的估算销售额对比", height=260)

    st.subheader("价格带与估算销售额")
    vertical_bar(price_bands, "price_band", "est_sales", "各价格带的估算销售额，1000 元以上和 100—299 元较高", height=320)

    st.subheader("估算销售额 Top 10 店铺")
    horizontal_bar(top_shops, "shop_name", "est_sales", "估算销售额最高的店铺是乐高官方旗舰店", height=420)

    with st.expander("省域（店铺/发货地）Top 10 与数据表"):
        st.dataframe(provinces, width="stretch", hide_index=True, alt="按店铺或发货地统计的大陆省份 Top 10")
        st.dataframe(shop_type, width="stretch", hide_index=True, alt="三种渠道的商品数、均价、估算销售额和占比")

with tab2:
    total_tmall_sales = tmall_age["total_sales"].sum()
    age_5_11 = tmall_age.loc[tmall_age["age_group"].isin(["5-7岁", "8-11岁"]), "total_sales"].sum()
    day_share = age_5_11 / total_tmall_sales * 100
    adult = tmall_age.loc[tmall_age["age_group"] == "16+岁"].iloc[0]

    with st.container(horizontal=True):
        st.metric("天猫销量合计", f"{total_tmall_sales:,.0f}", border=True)
        st.metric("5—11 岁销量占比", f"{day_share:.1f}%", border=True)
        st.metric("16+ 岁均价", f"¥{adult['avg_price']:,.0f}", border=True)

    st.info(
        f"5—7 岁和 8—11 岁合计贡献约 {day_share:.1f}% 的销量；"
        f"16+ 岁产品均价约 ¥{adult['avg_price']:,.0f}，但销量占比仅 {adult['sales_share_pct']:.1f}%。",
        title="年龄结构",
    )

    st.subheader("各年龄层销量")
    age_order = ["0-4岁", "5-7岁", "8-11岁", "12-15岁", "16+岁", "未知"]
    age_chart = (
        tmall_age.set_index("age_group")
        .reindex(age_order)
        .reset_index()
        .rename(columns={"age_group": "age_group"})
    )
    vertical_bar(age_chart, "age_group", "total_sales", "乐高天猫旗舰店各年龄层的销量", height=320)

    st.subheader("天猫旗舰店销量 Top 10 产品")
    st.dataframe(tmall_top, width="stretch", hide_index=True, alt="天猫旗舰店销量最高的 10 个产品及均价、评论数")
