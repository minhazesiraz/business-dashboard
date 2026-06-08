import streamlit as st
import pandas as pd
import psycopg2
import os
from dotenv import load_dotenv
import matplotlib.pyplot as plt

# ১. .env ফাইল থেকে সিক্রেট পাসওয়ার্ডগুলো লোড করা
load_dotenv()

# ২. ডেটাবেস থেকে ডেটা আনার জন্য একটি ফাংশন তৈরি
# @st.cache_data ব্যবহার করা হয় যাতে ইউজার ফিল্টার চেঞ্জ করলে বারবার ডেটাবেসে হিট না করে, এতে অ্যাপ ফাস্ট থাকে!
@st.cache_data
def load_data():
    try:
        connection = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            port=os.getenv("DB_PORT")
        )
        # SQL দিয়ে পুরো টেবিল আনা এবং সরাসরি Pandas DataFrame-এ রূপান্তর করা
        query = "SELECT * FROM daily_sales;"
        df = pd.read_sql(query, connection)
        connection.close()
        return df
    except Exception as e:
        st.error(f"ডেটাবেস কানেকশন এরর: {e}")
        return pd.DataFrame()

# ৩. UI/UX এবং পেজ লেআউট সেটআপ
st.set_page_config(page_title="Business Dashboard", page_icon="📈", layout="wide")
st.title("📈 RRP Agro - Business Operations Dashboard")
st.markdown("দৈনন্দিন সেলস এবং রেভিনিউ ট্র্যাকিং সিস্টেম")

# ডেটা লোড করা
df = load_data()

# ডেটাবেস ফাঁকা থাকলে ওয়ার্নিং দেখানো
if df.empty:
    st.warning("কোনো ডেটা পাওয়া যায়নি! দয়া করে আগে `setup_db.py` রান করুন।")
else:
    # ৪. সাইডবার (Sidebar) ফিল্টারিং মেনু তৈরি
    st.sidebar.header("🔍 ফিল্টার অপশন")
    
    # "All" অপশনসহ ক্যাটাগরি লিস্ট বানানো
    categories = ["All"] + df["product_category"].unique().tolist()
    selected_category = st.sidebar.selectbox("ক্যাটাগরি নির্বাচন করুন:", categories)

    # ইউজারের পছন্দ অনুযায়ী ডেটা ফিল্টার করা
    if selected_category != "All":
        filtered_df = df[df["product_category"] == selected_category]
    else:
        filtered_df = df

    # ৫. টপ সেকশন - সামারি বা KPIs (Key Performance Indicators) দেখানো
    st.markdown("### 📊 সামগ্রিক হিসাব (Overview)")
    col1, col2 = st.columns(2)
    
    total_revenue = filtered_df["total_revenue"].sum()
    total_items = filtered_df["quantity_sold"].sum()

    col1.metric("মোট আয় (Total Revenue)", f"৳ {total_revenue:,.2f}")
    col2.metric("মোট বিক্রি (Items Sold)", f"{total_items} টি")

    st.markdown("---")

    # ৬. মিডল সেকশন - গ্রাফ ও চার্ট
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("ক্যাটাগরি অনুযায়ী আয় (Bar Chart)")
        revenue_by_cat = filtered_df.groupby("product_category")["total_revenue"].sum()
        
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        revenue_by_cat.plot(kind="bar", ax=ax1, color="#10B981") # Tailwind এর Emerald কালার
        plt.xticks(rotation=45)
        plt.ylabel("Revenue (BDT)")
        plt.xlabel("Category")
        st.pyplot(fig1)

    with chart_col2:
        st.subheader("দৈনন্দিন সেলস ট্রেন্ড (Line Chart)")
        revenue_by_date = filtered_df.groupby("date")["total_revenue"].sum()
        
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        revenue_by_date.plot(kind="line", marker="o", ax=ax2, color="#3B82F6", linewidth=2) # Blue কালার
        plt.ylabel("Revenue (BDT)")
        plt.xlabel("Date")
        plt.grid(True, linestyle='--', alpha=0.5)
        st.pyplot(fig2)

    # ৭. বটম সেকশন - রিয়েল ডেটা টেবিল
    st.markdown("---")
    st.subheader("📋 বিস্তারিত ডেটা টেবিল")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)