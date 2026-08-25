import sqlite3
import pandas as pd
import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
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
    
    .price-text {
        color: #28a745;
        font-weight: bold;
        font-size: 15px;
        margin-top: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# توابع استخراج اطلاعات ترکیبی
# ----------------------------------------------------

def extract_thickness(dim_str):
    """کوچکترین عدد قبل از کلمه میلی‌متر را به عنوان ضخامت استخراج می‌کند"""
    if pd.isna(dim_str) or not isinstance(dim_str, str): 
        return None
    # پیدا کردن تمام متن تا قبل از کلمه میلی‌متر یا mm
    match = re.search(r'(.*?)(?:میلی|mm)', dim_str)
    if match:
        # استخراج تمام اعداد (صحیح یا اعشاری)
        nums = re.findall(r'\d+\.\d+|\d+', match.group(1))
        if nums:
            return min([float(n) for n in nums])
    return None

def extract_weight(dim_str):
    """عدد قبل از کلمه گرم را به عنوان وزن استخراج می‌کند"""
    if pd.isna(dim_str) or not isinstance(dim_str, str): 
        return None
    match = re.search(r'(\d+\.\d+|\d+)\s*(?:گرم|g)', dim_str)
    if match:
        return float(match.group(1))
    return None

# ----------------------------------------------------
# توابع کمکی
# ----------------------------------------------------

def fetch_and_update_price(product_id, product_link):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(product_link, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        price_el = soup.select_one('div.flex.max-w-max.flex-col.items-end.mr-auto')
        if price_el:
            price_el = price_el.find('p')
            if price_el:
                new_price = price_el.text.strip() + " تومان"
                
                conn = sqlite3.connect("products3.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE products SET price = ? WHERE id = ?", (new_price, product_id))
                conn.commit()
                conn.close()
                return new_price
        return None
    except Exception as e:
        return None

@st.dialog("مشخصات فنی موبایل")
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
            draw_box("روشنایی صفحه نمایش", detail[7])
            draw_box("نرخ تازه سازی", detail[8])
            draw_box("دوربین اصلی", detail[13])
            draw_box("امتیاز کاربران", detail[18])

        with col2:
            draw_box("رم (RAM)", detail[11])
            draw_box("شبکه اینترنت", detail[15])
            draw_box("مشخصات دوربین", detail[14])
            draw_box("مقاومت در برابر آب", detail[6])
            draw_box("ابعاد/وزن", detail[9])
            draw_box("باتری", detail[16])
            draw_box("شارژر", detail[17])
    else:
        st.error("متاسفانه جزئیات این محصول در دیتابیس یافت نشد.")

# ----------------------------------------------------
# بارگذاری اولیه داده‌ها
# ----------------------------------------------------

conn1 = sqlite3.connect("products3.db")
df1 = pd.read_sql("SELECT * FROM products", conn1)
conn1.close()

conn2 = sqlite3.connect("products_complete3.db")
df2 = pd.read_sql("SELECT * FROM products", conn2)
conn2.close()

base_df = pd.merge(df1, df2, on='id', how='left')

# اعمال توابع استخراج ضخامت و وزن روی کل دیتافریم در همان ابتدا
if 'dimensions' in base_df.columns:
    base_df['extracted_thickness'] = base_df['dimensions'].apply(extract_thickness)
    base_df['extracted_weight'] = base_df['dimensions'].apply(extract_weight)

# استخراج لیست شرکت‌های سازنده
companies_list = ["همه"] + sorted([str(c) for c in base_df['company'].dropna().unique() if str(c).strip() != ""])

if 'filtered_df' not in st.session_state:
    st.session_state.filtered_df = base_df.copy()

if 'is_filtered' not in st.session_state:
    st.session_state.is_filtered = False

# نمایش عنوان فروشگاه
st.markdown("""
<div style='text-align: right; margin-bottom: 20px; padding: 10px; background-color: #f0f2f6; border-radius: 10px;'>
    <h2 style='color: #e21836; margin: 0;'>📱 فروشگاه موبایل تکنولایف</h2>
</div>
""", unsafe_allow_html=True)

# ---------------------- بخش جستجو و فیلتر پیشرفته --------------------------
with st.expander("🔍 جستجوی پیشرفته و فیلتر محصولات", expanded=not st.session_state.is_filtered):
    with st.form("search_form"):
        search_name = st.text_input('جستجو بر اساس نام موبایل:', placeholder='مثلاً Samsung Galaxy A54...')
        
        st.markdown("<div style='text-align: right; font-weight: bold; margin-bottom: 10px;'>فیلترهای تخصصی:</div>", unsafe_allow_html=True)
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        
        with f_col1:
            company_filter = st.selectbox("شرکت سازنده", companies_list)
            cpu_filter = st.selectbox("پردازنده (CPU)", ["همه", "Snapdragon", "Exynos", "MediaTek", "Apple"])
            ram_filter = st.selectbox("مقدار رم (RAM)", ["همه", "4GB", "6GB", "8GB", "12GB", "16GB"])
            battery_filter = st.selectbox("ظرفیت باتری", ["همه", "زیر 4000", "4000 تا 5000", "بالای 5000"])
            network_filter = st.selectbox("شبکه اینترنت", ["همه", "5G", "4G"])
            
        with f_col2:
            storage_filter = st.selectbox("حافظه داخلی", ["همه", "64GB", "128GB", "256GB", "512GB", "1TB"])
            camera_mp = st.selectbox("مگاپیکسل دوربین اصلی", ["همه", "12MP", "48MP", "50MP", "64MP", "108MP", "200MP"])
            camera_value = st.selectbox("ارزش و کیفیت دوربین", [
                "همه", 
                "حرفه‌ای (دارای لرزشگیر OIS)", 
                "دیافراگم باز (فوق‌العاده در نور کم)", 
                "اقتصادی / معمولی"
            ])
            display_filter = st.selectbox("پنل صفحه نمایش", ["همه", "AMOLED", "OLED", "IPS", "Retina","LCD"])
            
        with f_col3:
            refresh_rate_filter = st.selectbox("نرخ تازه‌سازی", ["همه", "60 هرتز", "90 هرتز", "120 هرتز", "144 هرتز و بیشتر"])
            brightness_filter = st.selectbox("روشنایی صفحه", ["همه", "زیر 1000 نیت", "1000 تا 2000 نیت", "بالای 2000 نیت"])
            water_filter = st.selectbox("مقاومت در برابر آب", [
                "همه", 
                "پرچمدار (IP68)", 
                "میان‌رده عالی (IP67)", 
                "پاشش آب (IP54/IP53)", 
                "بدون گواهی"
            ])
            rating_filter = st.selectbox("امتیاز کاربران", ["همه", "بالای 4", "بالای 4.5", "همه امتیازها"])

        with f_col4:
            min_price = st.text_input("حداقل قیمت:", placeholder="بدون ویرگول...")
            max_price = st.text_input("حداکثر قیمت:", placeholder="بدون ویرگول...")
            
            st.markdown("<div style='font-size: 13px; color: gray; margin-bottom:5px; margin-top:5px;'>ابعاد و طراحی:</div>", unsafe_allow_html=True)
            max_thickness = st.number_input("ضخامت گوشی کمتر از (میلی‌متر)", min_value=5.0, max_value=20.0, value=20.0, step=0.1)
            max_weight = st.number_input("وزن گوشی کمتر از (گرم)", min_value=100.0, max_value=500.0, value=500.0, step=5.0)

        submit_search = st.form_submit_button("جستجو و اعمال فیلترها", type="primary")
        clear_filter = st.form_submit_button("حذف فیلترها / نمایش همه")

# ---------------------- اعمال منطق جستجو و فیلترها --------------------------
if clear_filter:
    st.session_state.filtered_df = base_df.copy()
    st.session_state.is_filtered = False
    st.rerun()

if submit_search:
    temp_df = base_df.copy()
    
    if search_name:
        temp_df = temp_df[temp_df['name'].str.contains(search_name, case=False, na=False)]
        
    if company_filter != "همه":
        temp_df = temp_df[temp_df['company'].astype(str).str.contains(company_filter, case=False, na=False)]

    if cpu_filter != "همه":
        temp_df = temp_df[temp_df['cpu_title'].str.contains(cpu_filter, case=False, na=False)]
        
    if ram_filter != "همه":
        ram_num = ram_filter.replace('GB', '')
        temp_df = temp_df[temp_df['ram_title'].str.contains(ram_num, na=False)]
        
    if storage_filter != "همه":
        storage_num = storage_filter.replace('GB', '').replace('TB', '')
        temp_df = temp_df[temp_df['hard_title'].str.contains(storage_num, na=False)]
        
    if camera_mp != "همه":
        cam_num = camera_mp.replace('MP', '')
        temp_df = temp_df[temp_df['camera_title'].str.contains(cam_num, na=False)]
        
    if camera_value != "همه":
        if "OIS" in camera_value:
            temp_df = temp_df[temp_df['camera_level_title'].str.contains("لرزشگیر", case=False, na=False)]
        elif "دیافراگم باز" in camera_value:
            pass # قابلیت توسعه بر اساس دیافراگم

    if network_filter != "همه":
        temp_df = temp_df[temp_df['network_title'].str.contains(network_filter, case=False, na=False)]

    if display_filter != "همه":
        temp_df = temp_df[temp_df['display_title'].str.contains(display_filter, case=False, na=False)]

    if battery_filter != "همه":
        temp_df['bat_num'] = temp_df['battery_title'].astype(str).str.extract(r'(\d{4})').astype(float)
        if battery_filter == "زیر 4000":
            temp_df = temp_df[temp_df['bat_num'] < 4000]
        elif battery_filter == "4000 تا 5000":
            temp_df = temp_df[(temp_df['bat_num'] >= 4000) & (temp_df['bat_num'] <= 5000)]
        elif battery_filter == "بالای 5000":
            temp_df = temp_df[temp_df['bat_num'] > 5000]

    # فیلتر نرخ تازه سازی
    if refresh_rate_filter != "همه":
        temp_df['rate_num'] = temp_df['displayRate'].astype(str).str.extract(r'(\d{2,3})').astype(float)
        if refresh_rate_filter == "60 هرتز":
            temp_df = temp_df[temp_df['rate_num'] == 60]
        elif refresh_rate_filter == "90 هرتز":
            temp_df = temp_df[temp_df['rate_num'] == 90]
        elif refresh_rate_filter == "120 هرتز":
            temp_df = temp_df[temp_df['rate_num'] == 120]
        elif refresh_rate_filter == "144 هرتز و بیشتر":
            temp_df = temp_df[temp_df['rate_num'] >= 144]

    # فیلتر روشنایی
    if brightness_filter != "همه":
        temp_df['nit_num'] = temp_df['displayNit'].astype(str).str.extract(r'(\d{3,4})').astype(float)
        if brightness_filter == "زیر 1000 نیت":
            temp_df = temp_df[temp_df['nit_num'] < 1000]
        elif brightness_filter == "1000 تا 2000 نیت":
            temp_df = temp_df[(temp_df['nit_num'] >= 1000) & (temp_df['nit_num'] <= 2000)]
        elif brightness_filter == "بالای 2000 نیت":
            temp_df = temp_df[temp_df['nit_num'] > 2000]

    # فیلتر مقاومت در برابر آب
    if water_filter != "همه":
        if "IP68" in water_filter:
            temp_df = temp_df[temp_df['water'].astype(str).str.contains("IP68", case=False, na=False)]
        elif "IP67" in water_filter:
            temp_df = temp_df[temp_df['water'].astype(str).str.contains("IP67", case=False, na=False)]
        elif "IP54/IP53" in water_filter:
            temp_df = temp_df[temp_df['water'].astype(str).str.contains("IP54|IP53", case=False, na=False)]
        elif "بدون گواهی" in water_filter:
            temp_df = temp_df[~temp_df['water'].astype(str).str.contains("IP", case=False, na=False)]

    # فیلتر ضخامت و وزن
    if max_thickness < 20.0:
        temp_df = temp_df[temp_df['extracted_thickness'] <= max_thickness]
    
    if max_weight < 500.0:
        temp_df = temp_df[temp_df['extracted_weight'] <= max_weight]

    # فیلتر امتیاز کاربران
    if rating_filter != "همه" and rating_filter != "همه امتیازها":
        temp_df['rat_num'] = temp_df['user_rating'].astype(str).str.extract(r'(\d+\.\d+|\d+)').astype(float)
        if "4.5" in rating_filter:
            temp_df = temp_df[temp_df['rat_num'] >= 4.5]
        elif "4" in rating_filter:
            temp_df = temp_df[temp_df['rat_num'] >= 4.0]

    # فیلتر قیمت
    temp_df['price_num'] = temp_df['price'].astype(str).str.replace(',', '').str.extract(r'(\d+)').astype(float)
    if min_price and min_price.isdigit():
        temp_df = temp_df[temp_df['price_num'] >= float(min_price)]
    if max_price and max_price.isdigit():
        temp_df = temp_df[temp_df['price_num'] <= float(max_price)]

    st.session_state.filtered_df = temp_df
    st.session_state.is_filtered = True
    st.rerun()

st.markdown("---")

# ---------------------- نمایش محصولات --------------------------
current_df = st.session_state.filtered_df

if current_df.empty:
    st.warning("هیچ موبایلی با این مشخصات یافت نشد.")
else:
    if st.session_state.is_filtered:
        st.success(f"تعداد {len(current_df)} محصول با فیلترهای شما یافت شد.")
        
    cols = st.columns(4)
    for i, row in current_df.reset_index(drop=True).iterrows():
        with cols[i % 4]:
            with st.container(border=True):
                st.image(row["image"], width="stretch")
                
                name = row["name"]
                short_name = name[:45] + "..." if len(name) > 45 else name
                st.markdown(f"<div dir='auto' style='height: 45px; font-weight: bold; font-size: 14px;'>{short_name}</div>", unsafe_allow_html=True)
                
                price_col, btn_col = st.columns([3, 1])
                with price_col:
                    st.markdown(f"<div dir='rtl' class='price-text'>{row['price']}</div>", unsafe_allow_html=True)
                with btn_col:
                    if st.button("🔄", key=f"refresh_{row['id']}", help="به‌روزرسانی قیمت"):
                        with st.spinner("..."):
                            updated_price = fetch_and_update_price(row["id"], row["link"])
                            if updated_price:
                                st.toast(f"✅ قیمت جدید: {updated_price}")
                                st.rerun()
                            else:
                                st.toast("❌ دریافت قیمت جدید با خطا مواجه شد.")
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    st.link_button("خرید", row["link"], width="stretch")
                with col_btn2:
                    if st.button("جزئیات", key=f"btn_{row['id']}", width="stretch"):
                        show_details(row["id"])