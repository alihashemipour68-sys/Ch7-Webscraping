import sqlite3
import pandas as pd
import streamlit as st
import Func_to_search
import app_gemini

# تنظیمات صفحه
st.set_page_config(layout="wide", page_title="فروشگاه موبایل تکنولایف")

# استایل‌های CSS 
st.markdown("""
    <style>
    /* راست‌چین کردن کل اپلیکیشن */
    .stApp, div[data-testid="stDialog"] {
        direction: rtl;
    }
    
    /* رفع مشکل به هم ریختگی ترکیب فارسی و انگلیسی */
    * {
        unicode-bidi: isolate;
    }

    /* استایل اختصاصی برای باکس‌های جزئیات موبایل */
    .detail-box {
        background-color: #f8f9fa;
        padding: 12px;
        border-radius: 8px;
        border: 1px solid #e0e0e0;
        margin-bottom: 12px;
        direction: rtl;
        text-align: right;
    }
    .detail-title {
        color: #ff4b4b;
        font-weight: bold;
        font-size: 13px;
    }
    .detail-value {
        font-size: 14px;
        color: #212529;
        line-height: 1.6;
    }
    </style>
""", unsafe_allow_html=True)

# تابع پاپ‌آپ (Dialog) برای نمایش جزئیات
@st.dialog("مشخصات فنی موبایل")
def show_details(product_id):
    conn2 = sqlite3.connect("products_complete2.db")
    cursor = conn2.cursor()
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    detail = cursor.fetchone()
    conn2.close()

    if detail:
        st.markdown(f"#### {detail[1]}")
        if detail[2]:
            st.markdown(f'<div dir="auto" style="font-size: 14px; color: gray; margin-bottom: 20px;">{detail[2]}</div>', unsafe_allow_html=True)
        
        def draw_box(title, value):
            val = value if value else "نامشخص"
            st.markdown(f"""
            <div class="detail-box">
                <div class="detail-title">{title}</div>
                <div class="detail-value" dir="auto">{val}</div>
            </div>
            """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            draw_box("پردازنده (CPU)", detail[3])
            draw_box("حافظه داخلی", detail[5])
            draw_box("صفحه نمایش", detail[7])
            draw_box("دوربین اصلی", detail[8])
            draw_box("باتری", detail[11])
            draw_box("امتیاز کاربران", detail[13])

        with col2:
            draw_box("پردازنده گرافیکی (GPU)", detail[4])
            draw_box("رم (RAM)", detail[6])
            draw_box("شبکه اینترنت", detail[10])
            draw_box("مشخصات دوربین", detail[9])
            draw_box("شارژر", detail[12])
            
    else:
        st.error("متاسفانه جزئیات این محصول در دیتابیس یافت نشد.")

# ----------------------------------------------------
# بدنه اصلی برنامه
# ----------------------------------------------------

# خواندن اطلاعات پایه
conn = sqlite3.connect("products3.db")
df = pd.read_sql("select * from products", conn)
conn.close()

# نمایش عنوان فروشگاه در سمت راست با استایل زیبا
st.markdown("""
<div style='text-align: right; margin-bottom: 20px; padding: 10px; background-color: #f0f2f6; border-radius: 10px;'>
    <h2 style='color: #e21836; margin: 0;'>📱 فروشگاه موبایل تکنولایف</h2>
</div>
""", unsafe_allow_html=True)

# ---------------------- بخش جستجو و فیلتر پیشرفته --------------------------
# استفاده از Expander برای اینکه صفحه شلوغ نشود
with st.expander("🔍 جستجوی پیشرفته و فیلتر محصولات", expanded=True):
    with st.form("search_form"):
        # ردیف اول: جستجوی نام
        search_name = st.text_input('جستجو بر اساس نام موبایل:', placeholder='مثلاً Samsung Galaxy A54...')
        
        st.markdown("**فیلترهای تخصصی (جهت توسعه آینده):**")
        # ردیف دوم: فیلترهای چندگانه (در ۳ ستون)
        f_col1, f_col2, f_col3 = st.columns(3)
        
        with f_col1:
            cpu_filter = st.selectbox("پردازنده (CPU)", ["همه", "Snapdragon", "Exynos", "MediaTek", "Apple A-Series"])
            ram_filter = st.selectbox("مقدار رم (RAM)", ["همه", "4GB", "6GB", "8GB", "12GB", "16GB"])
            battery_filter = st.selectbox("ظرفیت باتری", ["همه", "زیر 4000", "4000 تا 5000", "بالای 5000"])
            
        with f_col2:
            storage_filter = st.selectbox("حافظه داخلی", ["همه", "64GB", "128GB", "256GB", "512GB", "1TB"])
            camera_mp = st.selectbox("مگاپیکسل دوربین", ["همه", "12MP", "48MP", "50MP", "64MP", "108MP", "200MP"])
            camera_value = st.selectbox("ارزش واقعی دوربین", ["همه", "عالی", "خوب", "متوسط", "اقتصادی"])
            
        with f_col3:
            min_price = st.text_input("حداقل قیمت (تومان):", placeholder="مثلا 5,000,000")
            max_price = st.text_input("حداکثر قیمت (تومان):", placeholder="مثلا 50,000,000")
            
        # دکمه اعمال فیلتر
        submit_search = st.form_submit_button("جستجو و اعمال فیلترها", type="primary")

# ---------------------- اعمال منطق جستجو --------------------------
# اگر کاربر چیزی سرچ کرده باشد، دیتافریم (df) را آپدیت می‌کنیم
if submit_search:
    if search_name:
        # جستجو بر اساس نام (بدون حساسیت به حروف کوچک و بزرگ)
        df = df[df['name'].str.contains(search_name, case=False, na=False)]
    
    # نکته برای شما: در آینده منطق مربوط به بقیه فیلترها (مثل قیمت و رم) 
    # را هم می‌توانید همینجا اضافه کنید تا روی df اعمال شوند.

st.markdown("---")

# ---------------------- نمایش محصولات --------------------------
if df.empty:
    st.warning(f"هیچ موبایلی با نام '{search_name}' یافت نشد.")
else:
    st.success(f"{len(df)} محصول یافت شد.")
    # ایجاد ستون‌ها برای نمایش گرید کارت‌ها (4 ستون در هر ردیف)
    cols = st.columns(4)

    # استفاده از reset_index تا شمارنده i درست کار کند
    for i, row in df.reset_index(drop=True).iterrows():
        with cols[i % 4]:
            with st.container(border=True):
                st.image(row["image"], width="stretch")
                
                name = row["name"]
                short_name = name[:45] + "..." if len(name) > 45 else name
                st.markdown(f"<div dir='auto' style='height: 45px; font-weight: bold; font-size: 14px;'>{short_name}</div>", unsafe_allow_html=True)
                
                st.markdown(f"<div dir='rtl' style='color: #28a745; margin-bottom: 15px; font-size: 15px;'>{row['price']}</div>", unsafe_allow_html=True)
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    st.link_button("خرید", row["link"], width="stretch")
                with col_btn2:
                    if st.button("جزئیات", key=f"btn_{row['id']}", width="stretch"):
                        show_details(row["id"])