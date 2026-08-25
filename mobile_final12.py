import sqlite3
import pandas as pd
import streamlit as st
import requests
from bs4 import BeautifulSoup
import re

# ----------------------------------------------------
# تنظیمات صفحه و استایل‌های CSS
# ----------------------------------------------------
st.set_page_config(layout="wide", page_title="فروشگاه موبایل تکنولایف")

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
    
    .expert-badge {
        background-color: #e21836;
        color: white;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# توابع استخراج اطلاعات ترکیبی
# ----------------------------------------------------
def extract_thickness(dim_str):
    if pd.isna(dim_str) or not isinstance(dim_str, str): 
        return None
    match = re.search(r'(.*?)(?:میلی|mm)', dim_str)
    if match:
        nums = re.findall(r'\d+\.\d+|\d+', match.group(1))
        if nums:
            return min([float(n) for n in nums])
    return None

def extract_weight(dim_str):
    if pd.isna(dim_str) or not isinstance(dim_str, str): 
        return None
    match = re.search(r'(\d+\.\d+|\d+)\s*(?:گرم|g)', dim_str)
    if match:
        return float(match.group(1))
    return None

def fetch_and_update_price(product_id, product_link):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(product_link, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')

        price_el = soup.select_one('p.text-\\[19px\\].font-semiBold.\\!leading-5.xl\\:text-\\[22px\\]')
        if price_el:
            new_price = price_el.text.strip() + " تومان"
            conn = sqlite3.connect("products3.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE products SET price = ? WHERE id = ?", (new_price, product_id))
            conn.commit()
            conn.close()
            return new_price
        else:
            new_price = "ناموجود"
            conn = sqlite3.connect("products3.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE products SET price = ? WHERE id = ?", (new_price, product_id))
            conn.commit()
            conn.close()
            return new_price
            
    except Exception:
        return None

@st.dialog("مشخصات فنی موبایل")
def show_details(product_id):
    conn2 = sqlite3.connect("products_complete3.db")
    cursor = conn2.cursor()
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    detail = cursor.fetchone()
    conn2.close()

    if detail:
        st.markdown(f'<h4 style="text-align: right; direction: rtl; margin-bottom: 15px;">{detail[1]}</h4>', unsafe_allow_html=True)
        if detail[3]:
            st.markdown(f'<div dir="rtl" style="font-size: 14px; color: gray; margin-bottom: 20px; text-align: right;">{detail[2]}</div>', unsafe_allow_html=True)
        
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
# بارگذاری اولیه و پیش‌پردازش هوشمند داده‌ها
# ----------------------------------------------------
conn1 = sqlite3.connect("products3.db")
df1 = pd.read_sql("SELECT * FROM products", conn1)
conn1.close()

conn2 = sqlite3.connect("products_complete3.db")
df2 = pd.read_sql("SELECT * FROM products", conn2)
conn2.close()

base_df = pd.merge(df1, df2, on='id', how='left')

if 'dimensions' in base_df.columns:
    base_df['extracted_thickness'] = base_df['dimensions'].apply(extract_thickness)
    base_df['extracted_weight'] = base_df['dimensions'].apply(extract_weight)

base_df['bat_num'] = base_df['battery_title'].astype(str).str.extract(r'(\d{4,5})').astype(float)
base_df['rate_num'] = base_df['displayRate'].astype(str).str.extract(r'(\d{2,3})').astype(float)
base_df['nit_num'] = base_df['displayNit'].astype(str).str.extract(r'(\d{3,4})').astype(float)
base_df['price_num'] = base_df['price'].astype(str).str.replace(',', '').str.extract(r'(\d+)').astype(float)

companies_list = ["همه"] + sorted([str(c) for c in base_df['company'].dropna().unique() if str(c).strip() != ""])

# ----------------------------------------------------
# تعریف مقادیر پیش‌فرض و تابع کالبک ریست
# ----------------------------------------------------
default_states = {
    'search_name': "",
    'expert_class': "همه",
    'specialty_filter': "همه",
    'rating_filter': "همه",
    'weight_cat': "همه",
    'thick_cat': "همه",
    'water_filter': "همه",
    'company_filter': "همه",
    'ram_filter': "همه",
    'cpu_filter': "همه",
    'storage_filter': "همه",
    'display_filter': "همه",
    'camera_mp': "همه",
    'min_price': "",
    'max_price': "",
    'sort_option': "پیش‌فرض",
}

for key, val in default_states.items():
    if key not in st.session_state:
        st.session_state[key] = val

if 'filtered_df' not in st.session_state:
    st.session_state.filtered_df = base_df.copy()

if 'is_filtered' not in st.session_state:
    st.session_state.is_filtered = False

def reset_all_filters():
    """این تابع قبل از رندر شدن ویجت‌ها در دور بعد اجرا شده و خطا نمی‌دهد"""
    st.session_state.filtered_df = base_df.copy()
    st.session_state.is_filtered = False
    for k, v in default_states.items():
        st.session_state[k] = v

# ----------------------------------------------------
# رابط کاربری
# ----------------------------------------------------
st.markdown("""
<div style='text-align: right; margin-bottom: 20px; padding: 10px; background-color: #f0f2f6; border-radius: 10px;'>
    <h2 style='color: #e21836; margin: 0;'>📱 فروشگاه موبایل تکنولایف (داشبورد تخصصی)</h2>
</div>
""", unsafe_allow_html=True)

# ---------------------- بخش جستجو و فیلتر پیشرفته --------------------------
with st.expander("🎯 جستجوی تخصصی و فیلتر هوشمند محصولات", expanded=not st.session_state.is_filtered):
    with st.form("search_form"):
        search_name = st.text_input('جستجو بر اساس نام موبایل:', placeholder='مثلاً Samsung Galaxy S24 Ultra...', key="search_name")
        
        st.markdown("<div style='text-align: right; font-weight: bold; margin-bottom: 10px; color: #1f77b4;'>1️⃣ فیلترهای کاربری و تخصصی</div>", unsafe_allow_html=True)
        exp_col1, exp_col2, exp_col3 = st.columns(3)
        with exp_col1:
            expert_class = st.selectbox("کلاس و رده گوشی", [
                "همه", 
                "پرچمدار (بالاترین قدرت و کیفیت)", 
                "میان‌رده (ارزش خرید بالا)", 
                "اقتصادی (مقرون‌به‌صرفه)"
            ], key="expert_class")
        with exp_col2:
            specialty_filter = st.selectbox("پیشنهاد ویژه کاربری", [
                "همه",
                "گیمینگ (پردازنده قدرتمند + 120Hz به بالا)",
                "عکاسی حرفه‌ای (دارای لرزشگیر OIS یا دیافراگم باز)",
                "هیولای باتری (بیشتر از 5000 میلی‌آمپر)",
                "نمایشگر سینمایی (AMOLED/OLED روشن و روان)"
            ], key="specialty_filter")
        with exp_col3:
            rating_filter = st.selectbox("امتیاز کاربران", ["همه", "محبوب‌ترین‌ها (بالای 4.5)", "خوب (بالای 4)"], key="rating_filter")

        st.markdown("<div style='text-align: right; font-weight: bold; margin: 15px 0 10px 0; color: #1f77b4;'>2️⃣ طراحی، ابعاد و ارگونومی</div>", unsafe_allow_html=True)
        erg_col1, erg_col2, erg_col3 = st.columns(3)
        with erg_col1:
            weight_cat = st.selectbox("وزن دستگاه (ارگونومی)", [
                "همه",
                "خیلی سبک (زیر ۱۶۰ گرم)",
                "خوش‌دست و سبک (۱۶۰ تا ۱۹۰ گرم)",
                "معمولی (۱۹۰ تا ۲۱۰ گرم)",
                "سنگین و قطور (بالای ۲۱۰ گرم)"
            ], key="weight_cat")
        with erg_col2:
            thick_cat = st.selectbox("ضخامت گوشی", [
                "همه",
                "بسیار باریک و جذاب (زیر ۸ میلی‌متر)",
                "استاندارد (۸ تا ۹ میلی‌متر)",
                "ضخیم (بالای ۹ میلی‌متر)"
            ], key="thick_cat")
        with erg_col3:
            water_filter = st.selectbox("مقاومت در برابر آب", [
                "همه", "ضد آب کامل (IP68)", "مقاوم در آب (IP67)", "مقاوم در برابر پاشش (IP53/IP54)", "بدون گواهی رسمی"
            ], key="water_filter")

        st.markdown("<div style='text-align: right; font-weight: bold; margin: 15px 0 10px 0; color: #1f77b4;'>3️⃣ مشخصات سخت‌افزاری</div>", unsafe_allow_html=True)
        hw_col1, hw_col2, hw_col3, hw_col4 = st.columns(4)
        with hw_col1:
            company_filter = st.selectbox("شرکت سازنده", companies_list, key="company_filter")
            ram_filter = st.selectbox("مقدار رم (RAM)", ["همه", "4GB", "6GB", "8GB", "12GB", "16GB"], key="ram_filter")
        with hw_col2:
            cpu_filter = st.selectbox("خانواده پردازنده", ["همه", "Snapdragon", "Exynos", "MediaTek", "Apple"], key="cpu_filter")
            storage_filter = st.selectbox("حافظه داخلی", ["همه", "64GB", "128GB", "256GB", "512GB", "1TB"], key="storage_filter")
        with hw_col3:
            display_filter = st.selectbox("پنل صفحه نمایش", ["همه", "AMOLED", "OLED", "IPS", "Retina", "LCD"], key="display_filter")
            camera_mp = st.selectbox("مگاپیکسل دوربین اصلی", ["همه", "12MP", "48MP", "50MP", "64MP", "108MP", "200MP"], key="camera_mp")
        with hw_col4:
            min_price = st.text_input("حداقل قیمت:", placeholder="مثلا 10000000", key="min_price")
            max_price = st.text_input("حداکثر قیمت:", placeholder="مثلا 50000000", key="max_price")

        submit_search = st.form_submit_button("جستجو و اعمال فیلترها", type="primary")
        clear_filter = st.form_submit_button("حذف فیلترها / نمایش همه", on_click=reset_all_filters)

# ---------------------- اعمال منطق جستجو --------------------------
if submit_search:
    temp_df = base_df.copy()
    
    if search_name:
        temp_df = temp_df[temp_df['name'].str.contains(search_name, case=False, na=False)]
        
    if company_filter != "همه":
        temp_df = temp_df[temp_df['company'].astype(str).str.contains(company_filter, case=False, na=False)]
    if cpu_filter != "همه":
        temp_df = temp_df[temp_df['cpu_title'].astype(str).str.contains(cpu_filter, case=False, na=False)]
    if ram_filter != "همه":
        temp_df = temp_df[temp_df['ram_title'].astype(str).str.contains(ram_filter.replace('GB', ''), na=False)]
    if storage_filter != "همه":
        temp_df = temp_df[temp_df['hard_title'].astype(str).str.contains(storage_filter.replace('GB', '').replace('TB', ''), na=False)]
    if display_filter != "همه":
        temp_df = temp_df[temp_df['display_title'].astype(str).str.contains(display_filter, case=False, na=False)]
    if camera_mp != "همه":
        temp_df = temp_df[temp_df['camera_title'].astype(str).str.contains(camera_mp.replace('MP', ''), na=False)]

    if weight_cat != "همه":
        if "خیلی سبک" in weight_cat:
            temp_df = temp_df[temp_df['extracted_weight'] < 160]
        elif "خوش‌دست" in weight_cat:
            temp_df = temp_df[(temp_df['extracted_weight'] >= 160) & (temp_df['extracted_weight'] <= 190)]
        elif "معمولی" in weight_cat:
            temp_df = temp_df[(temp_df['extracted_weight'] > 190) & (temp_df['extracted_weight'] <= 210)]
        elif "سنگین" in weight_cat:
            temp_df = temp_df[temp_df['extracted_weight'] > 210]

    if thick_cat != "همه":
        if "بسیار باریک" in thick_cat:
            temp_df = temp_df[temp_df['extracted_thickness'] < 8.0]
        elif "استاندارد" in thick_cat:
            temp_df = temp_df[(temp_df['extracted_thickness'] >= 8.0) & (temp_df['extracted_thickness'] <= 9.0)]
        elif "ضخیم" in thick_cat:
            temp_df = temp_df[temp_df['extracted_thickness'] > 9.0]

    if expert_class != "همه":
        if "پرچمدار" in expert_class:
            temp_df = temp_df[temp_df['cpu_title'].astype(str).str.contains(r'Snapdragon 8|Apple A1[5-9]|Exynos 2|Dimensity 9', case=False, na=False, regex=True)]
        elif "میان‌رده" in expert_class:
            temp_df = temp_df[temp_df['cpu_title'].astype(str).str.contains(r'Snapdragon 7|Snapdragon 6|Exynos 1[3-5]|Dimensity 8|Dimensity 7', case=False, na=False, regex=True)]
        elif "اقتصادی" in expert_class:
            temp_df = temp_df[temp_df['cpu_title'].astype(str).str.contains(r'Helio|Unisoc|Snapdragon 4|Exynos 8', case=False, na=False, regex=True)]

    if specialty_filter != "همه":
        if "گیمینگ" in specialty_filter:
            temp_df = temp_df[(temp_df['cpu_title'].astype(str).str.contains(r'Snapdragon 8|Snapdragon 7|Apple|Dimensity 8|Dimensity 9', case=False, regex=True)) & 
                              (temp_df['rate_num'] >= 120)]
        elif "عکاسی" in specialty_filter:
            temp_df = temp_df[temp_df['camera_level_title'].astype(str).str.contains(r'OIS|لرزشگیر|f/1\.[4-7]', case=False, regex=True)]
        elif "هیولای باتری" in specialty_filter:
            temp_df = temp_df[temp_df['bat_num'] > 5000]
        elif "نمایشگر سینمایی" in specialty_filter:
            temp_df = temp_df[(temp_df['display_title'].astype(str).str.contains(r'AMOLED|OLED', case=False, regex=True)) & 
                              (temp_df['rate_num'] >= 120) & 
                              (temp_df['nit_num'] >= 1000)]

    if water_filter != "همه":
        if "IP68" in water_filter:
            temp_df = temp_df[temp_df['water'].astype(str).str.contains("IP68", case=False, na=False)]
        elif "IP67" in water_filter:
            temp_df = temp_df[temp_df['water'].astype(str).str.contains("IP67", case=False, na=False)]
        elif "IP53/IP54" in water_filter:
            temp_df = temp_df[temp_df['water'].astype(str).str.contains("IP53|IP54", case=False, na=False)]
        elif "بدون گواهی" in water_filter:
            temp_df = temp_df[~temp_df['water'].astype(str).str.contains("IP", case=False, na=False)]

    if rating_filter != "همه":
        temp_df['rat_num'] = temp_df['user_rating'].astype(str).str.extract(r'(\d+\.\d+|\d+)').astype(float)
        if "4.5" in rating_filter:
            temp_df = temp_df[temp_df['rat_num'] >= 4.5]
        elif "4" in rating_filter:
            temp_df = temp_df[temp_df['rat_num'] >= 4.0]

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
    st.warning("هیچ موبایلی با این مشخصات یافت نشد. لطفاً فیلترها را کمی تغییر دهید.")
else:
    info_col, sort_col = st.columns([3, 1])
    
    with info_col:
        if st.session_state.is_filtered:
            st.success(f"تعداد {len(current_df)} محصول با فیلترهای تخصصی شما یافت شد.")
            
    with sort_col:
        sort_option = st.selectbox(
            "مرتب‌سازی بر اساس:",
            ["پیش‌فرض", "ارزان‌ترین به گران‌ترین", "گران‌ترین به ارزان‌ترین"],
            key="sort_option"
        )

    if sort_option == "ارزان‌ترین به گران‌ترین":
        current_df = current_df.sort_values(by='price_num', ascending=True, na_position='last')
    elif sort_option == "گران‌ترین به ارزان‌ترین":
        current_df = current_df.sort_values(by='price_num', ascending=False, na_position='last')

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
                                st.session_state.filtered_df.loc[st.session_state.filtered_df['id'] == row['id'], 'price'] = updated_price
                                st.rerun()
                            else:
                                st.toast("❌ دریافت قیمت جدید با خطا مواجه شد.")
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    st.link_button("خرید", row["link"], width="stretch")
                with col_btn2:
                    if st.button("جزئیات", key=f"btn_{row['id']}", width="stretch"):
                        show_details(row["id"])