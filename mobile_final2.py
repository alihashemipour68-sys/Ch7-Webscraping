import streamlit as st
import sqlite3
import pandas as pd

# اتصال به دیتابیس
def load_data():
    conn = sqlite3.connect("products_complete3.db")
    df = pd.read_sql_query("SELECT * FROM products", conn)
    conn.close()
    return df

# نمایش جزئیات محصول
def show_details(product_id):
    conn2 = sqlite3.connect("products_complete3.db")
    cursor = conn2.cursor()
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    detail = cursor.fetchone()
    conn2.close()

    if detail:
        st.markdown(f"#### {detail[1]}")
        if detail[3]:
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
            draw_box("شرکت سازنده", detail[2])
            draw_box("پردازنده (CPU)", detail[4])
            draw_box("پردازنده گرافیکی (GPU)", detail[5])
            draw_box("حافظه داخلی", detail[10])
            draw_box("نوع صفحه نمایش", detail[12])
            draw_box("روشنایی صفحه نمایش", detail[7])  # روشنایی صفحه نمایش
            draw_box("نرخ تازه سازی", detail[8])  # نرخ تازه‌سازی
            draw_box("مقاومت در برابر آب", detail[9])  # مقاومت در برابر آب
            draw_box("ابعاد", detail[11])  # ابعاد
            draw_box("وزن", detail[14])  # وزن
            draw_box("دوربین اصلی", detail[13])
            draw_box("امتیاز کاربران", detail[18])

# راه‌اندازی اپلیکیشن Streamlit
st.title("مرور محصولات")

# بارگذاری داده‌ها
df = load_data()

# فیلترهای جستجو
st.sidebar.header("فیلتر جستجو")

# فیلتر شرکت سازنده
brands = df['brand'].unique().tolist()
selected_brand = st.sidebar.selectbox("شرکت سازنده", brands)

# فیلتر مقاومت در برابر آب
water_resistance_options = df['water_resistance'].unique().tolist()
selected_water_resistance = st.sidebar.selectbox("مقاومت در برابر آب", water_resistance_options)

# فیلتر روشنایی صفحه نمایش
brightness_options = df['screen_brightness'].unique().tolist()
selected_brightness = st.sidebar.selectbox("روشنایی صفحه نمایش", brightness_options)

# فیلتر نرخ تازه سازی
refresh_rate_options = df['refresh_rate'].unique().tolist()
selected_refresh_rate = st.sidebar.selectbox("نرخ تازه سازی", refresh_rate_options)

# فیلتر ابعاد و وزن
df['thickness'] = df['dimensions'].apply(lambda x: float(x.split()[-1].replace('mm', '').strip()) if 'mm' in x else None)
thickness_options = df['thickness'].dropna().unique().tolist()
selected_thickness = st.sidebar.selectbox("ضخامت (میلی‌متر)", thickness_options)

weight_options = df['weight'].unique().tolist()
selected_weight = st.sidebar.selectbox("وزن (گرم)", weight_options)

# فیلتر کردن داده‌ها بر اساس انتخاب‌ها
filtered_df = df[
    (df['brand'] == selected_brand) &
    (df['water_resistance'] == selected_water_resistance) &
    (df['screen_brightness'] == selected_brightness) &
    (df['refresh_rate'] == selected_refresh_rate) &
    (df['thickness'] == selected_thickness) &
    (df['weight'] == selected_weight)
]

# نمایش محصولات فیلتر شده
if not filtered_df.empty:
    for index, row in filtered_df.iterrows():
        st.markdown(f"### {row['name']}")
        if st.button(f"جزئیات {row['name']}", key=row['id']):
            show_details(row['id'])
else:
    st.write("محصولی یافت نشد.")