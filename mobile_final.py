import sqlite3
import pandas as pd
import streamlit as st

# تنظیمات صفحه
st.set_page_config(layout="wide", page_title="فروشگاه موبایل تکنولایف")

# استایل‌های CSS برای راست‌چین کردن، تنظیم فونت و رفع مشکل کلمات ترکیب فارسی/انگلیسی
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
        font-size: 13px; /* فونت کوچکتر برای عنوان */
        margin-bottom: 4px;
    }
    .detail-value {
        font-size: 14px; /* فونت نرمال برای مقدار */
        color: #212529;
        line-height: 1.6;
    }
    </style>
""", unsafe_allow_html=True)


# تابع پاپ‌آپ (Dialog) برای نمایش جزئیات
@st.dialog("مشخصات فنی موبایل")
def show_details(product_id):
    # اتصال به دیتابیس دوم برای خواندن جزئیات
    conn2 = sqlite3.connect("products_complete2.db")
    cursor = conn2.cursor()
    # فرض بر این است که ID در هر دو دیتابیس با هم مطابقت دارد
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    detail = cursor.fetchone()
    conn2.close()

    if detail:
        # detail index: 0:id, 1:header, 2:pol, 3:cpu, 4:gpu, 5:hard, 6:ram, 
        # 7:display, 8:camera, 9:camera_level, 10:network, 11:battery, 12:charger, 13:rating
        
        st.markdown(f"#### {detail[1]}") # Header (نام کامل گوشی)
        if detail[2]: # Pol (توضیحات کوتاه)
            st.markdown(f'<div dir="auto" style="font-size: 13px; color: gray; margin-bottom: 20px;">{detail[2]}</div>', unsafe_allow_html=True)
        
        # تابع کمکی برای رسم باکس‌های مشخصات
        def draw_box(title, value):
            val = value if value else "نامشخص"
            st.markdown(f"""
            <div class="detail-box">
                <div class="detail-title">{title}</div>
                <div class="detail-value" dir="auto">{val}</div>
            </div>
            """, unsafe_allow_html=True)

        # تقسیم جزئیات به دو ستون برای زیبایی بیشتر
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

# اتصال به دیتابیس اول و خواندن اطلاعات پایه
conn = sqlite3.connect("products3.db")
df = pd.read_sql("select * from products", conn)
conn.close()

st.markdown("### 📱 فروشگاه موبایل")
st.markdown("---")

# ایجاد ستون‌ها برای نمایش گرید کارت‌ها (4 ستون در هر ردیف)
cols = st.columns(4)

for i, row in df.iterrows():
    with cols[i % 4]:
        with st.container(border=True):
            # استفاده از use_container_width برای رفع ارور deprecated
            st.image(row["image"], use_container_width=True)
            
            # کوتاه کردن نام در صورت طولانی بودن تا کارت‌ها هم‌اندازه بمانند
            name = row["name"]
            short_name = name[:45] + "..." if len(name) > 45 else name
            st.markdown(f"<div dir='auto' style='height: 45px; font-weight: bold; font-size: 14px;'>{short_name}</div>", unsafe_allow_html=True)
            
            # نمایش قیمت
            st.markdown(f"<div dir='rtl' style='color: #28a745; margin-bottom: 15px; font-size: 15px;'>{row['price']}</div>", unsafe_allow_html=True)
            
            # دکمه‌های اکشن
            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                st.link_button("خرید", row["link"], use_container_width=True)
            with col_btn2:
                # کلید (key) یکتا برای هر دکمه ضروری است
                if st.button("جزئیات", key=f"btn_{row['id']}", use_container_width=True):
                    show_details(row["id"])