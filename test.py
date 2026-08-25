import requests
from bs4 import BeautifulSoup
import streamlit as st

class QuoteScraper:
    def __init__(self, url):
        self.url = url
        
    def fetch_data(self):
        """ارسال درخواست به سرور و دریافت کدهای صفحه"""
        response = requests.get(self.url)
        # کد 200 یعنی ارتباط موفقیت‌آمیز بوده است
        if response.status_code == 200:
            return response.text
        else:
            return None
            
    def parse_quotes(self, html_content):
        """تجزیه کدهای HTML و استخراج متن و نام نویسنده"""
        soup = BeautifulSoup(html_content, 'html.parser')
        quotes_data = []
        
        # پیدا کردن تمام بلوک‌هایی که کلاس quote دارند
        quote_blocks = soup.find_all('div', class_='quote')
        
        for block in quote_blocks:
            # استخراج متن نقل‌قول
            text = block.find('span', class_='text').text
            # استخراج نام نویسنده
            author = block.find('small', class_='author').text
            
            quotes_data.append({'text': text, 'author': author})
            
        return quotes_data

def main():
    # تنظیمات اولیه صفحه Streamlit
    st.set_page_config(page_title="Scraper Dash", layout="centered")
    st.title("🌐 استخراج داده از وب (Web Scraping)")
    st.write("این برنامه نقل‌قول‌های سایت quotes.toscrape.com را می‌خواند.")
    
    url = 'http://quotes.toscrape.com/'
    scraper = QuoteScraper(url)
    
    # ایجاد یک دکمه برای شروع فرآیند
    if st.button("شروع استخراج داده"):
        with st.spinner('در حال دریافت اطلاعات...'):
            html = scraper.fetch_data()
            
            if html:
                quotes = scraper.parse_quotes(html)
                st.success(f"تعداد {len(quotes)} نقل‌قول با موفقیت استخراج شد!")
                
                # نمایش داده‌ها در کارت‌های زیبا
                for q in quotes:
                    st.info(f"«{q['text']}» \n\n— **{q['author']}**")
            else:
                st.error("خطا در دریافت اطلاعات از سایت!")

if __name__ == "__main__":
    main()