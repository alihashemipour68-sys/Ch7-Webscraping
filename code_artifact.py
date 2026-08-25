import sqlite3
import pandas as pd
import streamlit as st

# تنظیمات اولیه صفحه (باید اولین دستور باشد)
st.set_page_config(layout="wide", page_title="فروشگاه موبایل تکنولایف", page_icon="📱")

# اضافه کردن CSS سفارشی برای راست‌چین کردن (RTL)، تغییر فونت و زیباسازی کارت‌ها
st.markdown("""
    <style>
        /* راست‌چین کردن کل صفحه برای زبان فارسی */
        .block-container {
            direction: rtl;
            text-align: right;
            font-family: 'Tahoma', 'Vazirmatn', sans-serif;
        }
        
        /* زیباسازی کانتینر مشخصات در پنجره پاپ‌آپ */
        .info-box {
            background-color: #f8f9fa;
            border-right: 4px solid #0052cc;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 15px;
            color: #333;
        }
        
        /* استایل دکمه‌ها */
        .stButton button {
            width: 100%;
            border-radius: 8px;
            border: 1px solid #0052cc;
            color: #0052cc;
            transition: all 0.3s;
        }
        .stButton button:hover {
            background-color: #0052cc;
            color: white;
        }
    </style>
""", unsafe_allow_html=True)

# توابع اتصال به دیتابیس‌ها و دریافت اطلاعات
@st.cache_data
def get_main_products():
    conn = sqlite3.connect("products3.db")
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df

def get_product_details(product_id):
    conn = sqlite3.connect("products_complete2.db")
    # فرض بر این است که ID در دیتابیس اول و دوم با هم مطابقت دارند
    query = f"SELECT * FROM products WHERE id = {product_id}"
    df = pd.read_sql(query, conn)
    conn.close()
    if not df.empty:
        return df.iloc[0]
    return None

# طراحی پنجره پاپ‌آپ (Dialog) برای نمایش مشخصات شکیل
@st.dialog("مشخصات کامل موبایل", width="large")
def show_details(product_id, image_url, price, link):
    details = get_product_details(product_id)
    
    if details is not None:
        # بخش هدر پاپ‌آپ (تصویر و نام کامل)
        col1, col2 = st.columns([1, 2])
        with col1:
            st.image(image_url, use_column_width=True)
            st.success(f"قیمت: {price}")
            st.link_button("مشاهده در سایت اصلی", link, use_container_width=True)
            
        with col2:
            st.subheader(details["header"] if details["header"] else "بدون نام")
            if details["pol"]:
                st.markdown(f"<div class='info-box'>{details['pol']}</div>", unsafe_allow_html=True)
            
            # امتیاز کاربران
            if details["user_rating"]:
                st.warning(f"⭐ امتیاز کاربران: {details['user_rating']}")
                
        st.markdown("---")
        st.markdown("### ⚙️ مشخصات فنی")
        
        # نمایش مشخصات فنی به صورت کارت‌های زیبا (Metrics)
        c1, c2, c3, c4 = st.columns(4)
        
        def safe_value(val):
            return val if pd.notna(val) and val else "نامشخص"

        with c1:
            st.metric(label="🧠 پردازنده (CPU)", value=safe_value(details['cpu_title']))
            st.metric(label="🔋 ظرفیت باتری", value=safe_value(details['battery_title']))
            
        with c2:
            st.metric(label="💾 رم (RAM)", value=safe_value(details['ram_title']))
            st.metric(label="⚡ شارژ سریع", value=safe_value(details['charger_title']))
            
        with c3:
            st.metric(label="💽 حافظه داخلی", value=safe_value(details['hard_title']))
            st.metric(label="📱 صفحه نمایش", value=safe_value(details['display_title']))
            
        with c4:
            st.metric(label="📸 دوربین", value=safe_value(details['camera_title']))
            st.metric(label="🌐 شبکه", value=safe_value(details['network_title']))
            
    else:
        st.error("متاسفانه جزئیات این محصول در دیتابیس دوم یافت نشد.")

# بدنه اصلی برنامه (نمایش گرید محصولات)
st.title("🛒 گالری موبایل‌های تکنولایف")
st.markdown("برای مشاهده اطلاعات دقیق هر مدل، روی دکمه **جزئیات** کلیک کنید.")
st.write("") # ایجاد فاصله

df_main = get_main_products()

# نمایش محصولات در 4 ستون
cols = st.columns(4)

for i, row in df_main.iterrows():
    # توزیع محصولات در ستون‌ها
    with cols[i % 4]:
        # ایجاد یک باکس دور هر محصول برای زیبایی
        with st.container(border=True):
            st.image(row["image"], use_column_width=True)
            
            # محدود کردن طول نام برای به هم نریختن ارتفاع کارت‌ها
            short_name = row["name"][:45] + "..." if len(row["name"]) > 45 else row["name"]
            st.markdown(f"**{short_name}**")
            
            st.markdown(f"<p style='color:green; font-weight:bold;'>{row['price']}</p>", unsafe_allow_html=True)
            
            # دکمه فراخوانی Dialog
            if st.button("🔍 جزئیات کامل", key=f"btn_details_{row['id']}"):
                show_details(row["id"], row["image"], row["price"], row["link"])