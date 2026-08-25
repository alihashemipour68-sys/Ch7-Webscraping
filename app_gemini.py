import sqlite3
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ۱. تنظیم مرورگر
options = webdriver.ChromeOptions()
# اگر نمی‌خواهید پنجره مرورگر باز شود، خط زیر را از کامنت خارج کنید:
# options.add_argument('--headless')

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

url = "https://www.technolife.com/category/mobile/mobile-phone"
driver.get(url)
time.sleep(3) # صبر برای بارگذاری اولیه

# ۲. اسکرول به پایین صفحه برای لود کامل همه محصولات
# (می‌توانید تعداد دفعات حلقه را بر اساس نیاز تغییر دهید)
last_height = driver.execute_script("return document.body.scrollHeight")
while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(4) # زمان انتظار جهت بارگذاری آیتم‌های جدید
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height

# ۳. دریافت HTML کامل پس از اسکرول
page_source = driver.page_source
driver.quit()

# ۴. پارس کردن کد با BeautifulSoup و ذخیره در دیتابیس
soup = BeautifulSoup(page_source, 'html.parser')

conn = sqlite3.connect("products3.db")
cursor = conn.cursor()
cursor.execute(''' CREATE TABLE IF NOT EXISTS products
 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price TEXT, image TEXT, link TEXT) ''')

cards = soup.select('section.relative.w-full')
print(f"تعداد کل محصولات یافت‌شده: {len(cards)}")

for card in cards:
    try:
        name_el = card.find('h2')
        if not name_el: continue
        name = name_el.text.strip()

        price_el = card.select_one('p.text-\\[22px\\].font-semiBold.leading-5')
        price = price_el.text.strip() if price_el else "ناموجود"

        img_el = card.select_one("a[href^='/product-'] img")
        image = 'https://www.technolife.com' + img_el.get('src') if img_el else ""

        link_el = card.select_one("a[href^='/product-']")
        link = 'https://www.technolife.com' + link_el.get('href') if link_el else ""

        cursor.execute('''INSERT INTO products(name,price,image,link) VALUES(?, ?, ?, ?)''', (name, price, image, link))
    except Exception as e:
        continue

conn.commit()
conn.close()
print('DONE')