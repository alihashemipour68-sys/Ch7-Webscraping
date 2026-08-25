import requests
import streamlit as st

# تنظیمات اولیه صفحه Streamlit
st.set_page_config(
    page_title="ویترین محصولات تکنولایف",
    page_icon="📱",
    layout="wide",
)

# استایل اختصاصی برای زیبا تر شدن کارت‌های محصول
st.markdown(
    """
    <style>
    .product-card {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        padding: 15px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: transform 0.2s, box-shadow 0.2s;
        text-align: right;
        direction: rtl;
    }
    .product-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.1);
    }
    .product-title {
        font-size: 15px;
        font-weight: bold;
        color: #1f2937;
        height: 45px;
        overflow: hidden;
        margin-bottom: 10px;
    }
    .product-price {
        font-size: 16px;
        font-weight: bold;
        color: #059669;
        margin-top: 10px;
    }
    .buy-btn {
        display: block;
        width: 100%;
        background-color: #e11d48;
        color: white !important;
        text-align: center;
        padding: 8px 0;
        border-radius: 8px;
        text-decoration: none;
        font-weight: bold;
        margin-top: 10px;
    }
    </style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=600)  # ذخیره موقت داده ها به مدت ۱۰ دقیقه برای سرعت بیشتر
def fetch_technolife_products():
    """دریافت لیست محصولات از ای‌پای‌آی تکنولایف"""
    url = "https://api.technolife.ir/api/v1/products/plp"

    # هدرها برای شبیه‌سازی درخواست مرورگر واقعی
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Origin": "https://www.technolife.ir",
        "Referer": "https://www.technolife.ir/",
    }

    params = {
        "only_available": "true",
        "code": "69_72_82",  # کد دسته‌بندی موبایل (قابل تغییر)
        "page": 1,
        "take": 12,
    }

    try:
        response = requests.get(
            url, headers=headers, params=params, timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("results", [])
        else:
            st.error(
                f"خطا در دریافت اطلاعات از تکنولایف (کد: {response.status_code})"
            )
            return []
    except Exception as e:
        st.error(f"ارتباط با سرور برقرار نشد: {e}")
        return []


# header اصلی UI
st.title("📱 ویترین آنلاین محصولات تکنولایف")
st.caption("طراحی شده با Streamlit | استخراج زنده اطلاعات")
st.divider()

# بارگذاری داده‌ها
with st.spinner("در حال دریافت جدیدترین محصولات از تکنولایف..."):
    products = fetch_technolife_products()

if not products:
    st.warning("هیچ محصولی یافت نشد یا دسترسی به سرور محدود شده است.")
else:
    # نمایش محصولات در ۳ ستون جذاب
    cols = st.columns(3)

    for index, item in enumerate(products):
        col = cols[index % 3]

        # استخراج فیلدهای مورد نیاز
        title = item.get("title", "بدون عنوان")
        code = item.get("code", "")
        product_url = f"https://www.technolife.ir/product-{code}"

        # دریافت تصویر محصول
        images = item.get("image_info", {})
        img_url = (
            images.get("medium", {}).get("host", "")
            + images.get("medium", {}).get("path", "")
            if images
            else "https://via.placeholder.com/300"
        )

        # دریافت قیمت
        seller_info = item.get("seller_info", {})
        price = seller_info.get("discount_price", 0) or seller_info.get(
            "price", 0
        )
        formatted_price = f"{price:,.0f} تومان" if price else "ناموجود"

        # ساخت کارت محصول در UI
        with col:
            st.markdown(
                f"""
                <div class="product-card">
                    <img src="{img_url}" style="width:100%; height:200px; object-fit:contain; border-radius:8px;">
                    <div class="product-title" title="{title}">{title}</div>
                    <div class="product-price">{formatted_price}</div>
                    <a href="{product_url}" target="_blank" class="buy-btn">مشاهده و خرید</a>
                </div>
            """,
                unsafe_allow_html=True,
            )