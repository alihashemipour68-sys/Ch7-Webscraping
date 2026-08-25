# text="گوشی موبایل پوکو مدل C85 4G دو سیم کارت ظرفیت 256 گیگابایت رم 8 گیگابایت"

# company=text.split()

# print(company[2])
import sqlite3
import pandas as pd
import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
import Func_to_search


product_link="https://www.technolife.com/product-149351/%DA%AF%D9%88%D8%B4%DB%8C-%D9%85%D9%88%D8%A8%D8%A7%D9%8A%D9%84-%D8%B3%D8%A7%D9%85%D8%B3%D9%88%D9%86%DA%AF-%D9%85%D8%AF%D9%84-galaxy-a07-4g-%D8%B8%D8%B1%D9%81%DB%8C%D8%AA-128-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA-%D8%B1%D9%85-4-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA"


headers = {'User-Agent': 'Mozilla/5.0'}
response = requests.get(product_link, headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

price_el = soup.select_one('p.text-\\[19px\\].font-semiBold.\\!leading-5.xl\\:text-\\[22px\\]')
if price_el:
        new_price = price_el.text.strip() + " تومان"
        print(new_price)
        # conn = sqlite3.connect("products3.db")
        # cursor = conn.cursor()
        # cursor.execute("UPDATE products SET price = ? WHERE id = ?", (new_price, product_id))
        # conn.commit()
        # conn.close()
        # return new_price


