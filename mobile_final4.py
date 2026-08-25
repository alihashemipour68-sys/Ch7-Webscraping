import sqlite3
import pandas as pd
import streamlit as st
import requests
from bs4 import BeautifulSoup
import Func_to_search

# تنظیمات صفحه
st.set_page_config(layout="wide", page_title="فروشگاه موبایل تکنولایف")

# استایل‌های CSS 
st.markdown("""
    <style>
    .stApp, div[data-testid="stDialog"] { direction: rtl; }
    * { unicode-bidi: isolate; }
    
    .detail-box {
        background-color: #f8f9fa;
        padding: 12px;
        border-radius: 8px;
        border: 1px solid #e0e0e0;
        margin-bottom: 12px;
        direction: rtl;
        text-align: right;
    }
    .detail-title { color: #ff4b4b; font-weight: bold; font-size: 13px; }
    .detail-value { font-size: 14px; color: #212529; line-height: 1.6; }
    
    /* استایل برای اینکه دکمه رفرش و قیمت زیباتر کنار هم قرار بگیرند */
    .price-text {
        color: #28a745;
        font-weight: bold;
        font-size: 15px;
        margin-top: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# توابع کمکی
# ----------------------------------------------------

# تابع دریافت لحظه‌ای قیمت از لینک اختصاصی خود محصول
def fetch_and_update_price(product_id, product_link):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(product_link, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # توجه: این Selector مخصوص صفحه داخلی محصول در سایت تکنولایف است.
        # ممکن است نیاز باشد بر اساس ساختار دقیق صفحه داخلی، این تگ را تنظیم کنید.
        # معمولا قیمت در تگی با استایل‌های مشخص قرار دارد. 
        # به عنوان مثال کلاس فرضی زیر را می‌گردیم:
        # price_el = soup.find(lambda tag: tag.name == "p" and "تومان" in tag.text and len(tag.text) < 30)
        price_el=soup.select_one('div.flex.max-w-max.flex-col.items-end.mr-auto')
        price_el=price_el.find('p')
        if price_el:
            new_price = price_el.text.strip()+"تومان"
            
            # آپدیت قیمت در دیتابیس
            conn = sqlite3.connect("products3.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE products SET price = ? WHERE id = ?", (new_price, product_id))
            conn.commit()
            conn.close()
            
            return new_price
        return None
    except Exception as e:
        return None

# تابع پاپ‌آپ (Dialog)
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

conn = sqlite3.connect("products3.db")
df = pd.read_sql("select * from products", conn)
conn.close()

st.markdown("""
<div style='text-align: right; margin-bottom: 20px; padding: 10px; background-color: #f0f2f6; border-radius: 10px;'>
    <h2 style='color: #e21836; margin: 0;'>📱 فروشگاه موبایل تکنولایف</h2>
</div>
""", unsafe_allow_html=True)

# ---------------------- بخش جستجو --------------------------
with st.expander("🔍 جستجوی پیشرفته و فیلتر محصولات", expanded=True):
    with st.form("search_form"):
        search_name = st.text_input('جستجو بر اساس نام موبایل:', placeholder='مثلاً Samsung Galaxy A54...')
        submit_search = st.form_submit_button("جستجو", type="primary")

if submit_search and search_name:
    df = df[df['name'].str.contains(search_name, case=False, na=False)]

st.markdown("---")

# ---------------------- نمایش محصولات --------------------------
if df.empty:
    st.warning(f"هیچ موبایلی با نام '{search_name}' یافت نشد.")
else:
    cols = st.columns(4)

    for i, row in df.reset_index(drop=True).iterrows():
        with cols[i % 4]:
            with st.container(border=True):
                st.image(row["image"], width="stretch")
                
                name = row["name"]
                short_name = name[:45] + "..." if len(name) > 45 else name
                st.markdown(f"<div dir='auto' style='height: 45px; font-weight: bold; font-size: 14px;'>{short_name}</div>", unsafe_allow_html=True)
                
                # ------ بخش نمایش قیمت و دکمه به‌روزرسانی ------
                price_col, btn_col = st.columns([3, 1])
                with price_col:
                    st.markdown(f"<div dir='rtl' class='price-text'>{row['price']}</div>", unsafe_allow_html=True)
                with btn_col:
                    # دکمه رفرش با آیکون و تولتیپ
                    if st.button("🔄", key=f"refresh_{row['id']}", help="به‌روزرسانی قیمت"):
                        with st.spinner("در حال دریافت..."):
                            updated_price = fetch_and_update_price(row["id"], row["link"])
                            if updated_price:
                                st.toast(f"✅ قیمت جدید: {updated_price}")
                                st.rerun() # رفرش صفحه برای نمایش قیمت جدید در رابط کاربری
                            else:
                                st.toast("❌ دریافت قیمت جدید با خطا مواجه شد.")
                # ---------------------------------------------
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    st.link_button("خرید", row["link"], width="stretch")
                with col_btn2:
                    if st.button("جزئیات", key=f"btn_{row['id']}", width="stretch"):
                        show_details(row["id"])