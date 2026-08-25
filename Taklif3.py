import requests
import sqlite3
from bs4 import BeautifulSoup

# هدرهای واقعی مرورگر Chrome 150 روی Windows 10 Pro (نسخه 22H2)
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
    'sec-ch-ua': '"Google Chrome";v="150", "Not?A_Brand";v="99", "Chromium";v="150"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-ch-ua-platform-version': '"10.0.0"',  # مخصوص ویندوز 10
    'DNT': '1',  # Do Not Track
}

url = "https://www.technolife.com/product-149347/%DA%AF%D9%88%D8%B4%DB%8C-%D9%85%D9%88%D8%A8%D8%A7%D9%8A%D9%84-%D8%B3%D8%A7%D9%85%D8%B3%D9%88%D9%86%DA%AF-%D9%85%D8%AF%D9%84-galaxy-a07-4g-%D8%B8%D8%B1%D9%81%DB%8C%D8%AA-64-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA-%D8%B1%D9%85-4-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA"

print("📡 در حال اتصال به سایت...")
try:
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    print(f"✅ وضعیت پاسخ: {response.status_code}")
    print(f"📊 حجم صفحه: {len(response.text):,} کاراکتر")
except requests.exceptions.RequestException as e:
    print(f"❌ خطا در اتصال به سایت: {e}")
    exit()

# بررسی محتوای دریافتی
if len(response.text) < 1000:
    print("⚠️ صفحه بسیار کوچک است - احتمالاً سایت درخواست را مسدود کرده!")
    print("نمونه محتوا:", response.text[:200])
    exit()

soup = BeautifulSoup(response.text, 'html.parser')

# اتصال به دیتابیس
conn = sqlite3.connect("products.db")
cursor = conn.cursor()

# ایجاد جدول
query = ''' CREATE TABLE IF NOT EXISTS products
 (id INTEGER PRIMARY KEY AUTOINCREMENT,
 header TEXT,
 pol TEXT,
 image TEXT,
 link TEXT,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
'''
cursor.execute(query)
conn.commit()
print("✅ دیتابیس آماده است")

# استخراج اطلاعات از صفحه محصول
print("🔍 در حال استخراج اطلاعات...")

# عنوان محصول
header_tag = soup.find('h1')
if header_tag:
    header = header_tag.text.strip()
    print(f"📌 عنوان: {header[:50]}...")
else:
    header = "نامشخص"
    print("⚠️ عنوان محصول پیدا نشد!")

# توضیحات محصول - با انتخابگرهای متنوع برای ویندوز 10
pol = None

# انتخابگرهای احتمالی برای توضیحات (بر اساس ساختار سایت)
possible_selectors = [
    'div.description p',
    'div.product-description p',
    'div.summary p',
    'div#description p',
    '.product-details p',
    'div.content p',
    'div#tab-description p',
    'div.short-description p',
    'div.description-content p'
]

for selector in possible_selectors:
    try:
        pol_tag = soup.select_one(selector)
        if pol_tag and pol_tag.text.strip():
            pol = pol_tag.text.strip()
            print(f"✅ توضیحات با انتخابگر '{selector}' پیدا شد")
            break
    except:
        continue

if not pol:
    # جستجوی کلی در بخش‌های محتمل
    desc_div = soup.find('div', class_=lambda x: x and any(word in x.lower() for word in ['description', 'details', 'summary', 'content']))
    if desc_div:
        pol = ' '.join([p.text.strip() for p in desc_div.find_all('p') if p.text.strip()])
        if pol:
            print("✅ توضیحات از بخش عمومی استخراج شد")
    
    if not pol:
        # آخرین راه: پیدا کردن تمام پاراگراف‌های اصلی
        main_content = soup.find('main') or soup.find('div', class_='main') or soup.find('div', id='main')
        if main_content:
            paragraphs = main_content.find_all('p')
            if paragraphs:
                pol = ' '.join([p.text.strip() for p in paragraphs[:3] if p.text.strip()])
        
        if not pol:
            pol = "توضیحاتی موجود نیست"
            print("⚠️ توضیحات پیدا نشد!")

# تصویر محصول
image = ""
image_selectors = [
    "div.product-image img",
    "div.gallery img",
    "img.product-image",
    "div.images img",
    "img.wp-post-image",
    "div.product-gallery img",
    "figure.product-image img"
]

for selector in image_selectors:
    try:
        image_tag = soup.select_one(selector)
        if image_tag and image_tag.get('src'):
            image = image_tag.get('src')
            print(f"✅ تصویر با انتخابگر '{selector}' پیدا شد")
            break
    except:
        continue

if image:
    # اصلاح آدرس تصویر
    if not image.startswith('http'):
        if image.startswith('//'):
            image = 'https:' + image
        elif image.startswith('/'):
            image = 'https://www.technolife.com' + image
        else:
            image = 'https://www.technolife.com/' + image
    print(f"🖼️ آدرس تصویر: {image[:60]}...")
else:
    print("⚠️ تصویر محصول پیدا نشد!")

# لینک محصول
link = url

# درج در دیتابیس
try:
    query = 'INSERT INTO products(header, pol, image, link) VALUES(?, ?, ?, ?)'
    cursor.execute(query, (header, pol, image, link))
    conn.commit()
    
    # دریافت ID رکورد درج شده
    product_id = cursor.lastrowid
    print(f"✅ محصول با ID '{product_id}' در دیتابیس ذخیره شد!")
    print(f"📝 خلاصه اطلاعات:")
    print(f"   - عنوان: {header[:40]}...")
    print(f"   - توضیحات: {pol[:40]}...")
    print(f"   - تصویر: {'دارد' if image else 'ندارد'}")
    
except sqlite3.Error as e:
    print(f"❌ خطا در ذخیره‌سازی دیتابیس: {e}")

# نمایش تعداد رکوردهای موجود
cursor.execute("SELECT COUNT(*) FROM products")
count = cursor.fetchone()[0]
print(f"📊 تعداد کل محصولات در دیتابیس: {count}")

conn.close()
print("✅ عملیات با موفقیت پایان یافت!")