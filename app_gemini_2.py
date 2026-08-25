import sqlite3
import time
from bs4 import BeautifulSoup
from selenium import webdriver

# ۱. تنظیم مرورگر
options = webdriver.ChromeOptions()
options.add_argument('--start-maximized') # باز شدن در حالت تمام‌صفحه
# options.add_argument('--headless')     # در صورت نیاز به اجرا در پس‌زمینه

driver = webdriver.Chrome(options=options)

url = "https://www.technolife.com/category/mobile/mobile-phone"
driver.get(url)
time.sleep(4) # انتظار برای بارگذاری اولیه‌

print("در حال اسکرول تدریجی جهت بارگذاری تمام محصولات...")

# ۲. اسکرول تدریجی (Step-by-Step) به انتهای صفحه
scroll_pause_time = 1.5
last_height = driver.execute_script("return document.body.scrollHeight")

while True:
    # اسکرول ۵۰۰ پیکسلی به پایین جهت تحریک لود شدن Lazy Loading
    for i in range(1, 10):
        driver.execute_script(f"window.scrollBy(0, 800);")
        time.sleep(0.5)

    time.sleep(scroll_pause_time)

    # بررسی تغییر ارتفاع صفحه
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        # یک بار دیگر برای اطمینان ۲ ثانیه صبر می‌کنیم
        time.sleep(2)
        check_height = driver.execute_script("return document.body.scrollHeight")
        if check_height == last_height:
            break # به انتهای واقعی صفحه رسیده‌ایم
    last_height = new_height

print("اسکرول کامل شد. در حال استخراج و ذخیره‌سازی داده‌ها...")

# ۳. استخراج کد HTML کامل
page_source = driver.page_source
driver.quit()

# ۴. پارس کردن داده‌ها با BeautifulSoup
soup = BeautifulSoup(page_source, 'html.parser')

conn = sqlite3.connect("products4.db")
cursor = conn.cursor()

# ایجاد جدول
cursor.execute(''' CREATE TABLE IF NOT EXISTS products
 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price TEXT, image TEXT, link TEXT UNIQUE) ''')

cards = soup.select('section.relative.w-full')
print(f"تعداد کل کارت‌های پیدا شده در HTML: {len(cards)}")

inserted_count = 0

for card in cards:
    try:
        # دریافت نام
        name_el = card.find('h2')
        if not name_el:
            continue
        name = name_el.text.strip()

        # دریافت قیمت
        price_el = card.select_one('p.text-\\[22px\\].font-semiBold.leading-5')
        price = price_el.text.strip() if price_el else "ناموجود"

        # دریافت لینک تصویر
        img_el = card.select_one("a[href^='/product-'] img")
        image = ""
        if img_el:
            image = img_el.get('src') or img_el.get('data-src') or ""
            if image and not image.startswith('http'):
                image = 'https://www.technolife.com' + image

        # دریافت لینک محصول
        link_el = card.select_one("a[href^='/product-']")
        link = ""
        if link_el:
            link = link_el.get('href')
            if link and not link.startswith('http'):
                link = 'https://www.technolife.com' + link

        if not link:
            continue

        # ذخیره در دیتابیس (جلوگیری از ثبت تکراری با INSERT OR IGNORE)
        query = '''
        INSERT OR IGNORE INTO products(name, price, image, link)
        VALUES(?, ?, ?, ?)
        '''
        cursor.execute(query, (name, price, image, link))
        if cursor.rowcount > 0:
            inserted_count += 1

    except Exception as e:
        continue

conn.commit()
conn.close()

print(f"عملیات با موفقیت انجام شد! تعداد محصولات ذخیره‌شده جدید در دیتابیس: {inserted_count}")