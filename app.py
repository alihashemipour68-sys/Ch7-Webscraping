import requests
from bs4 import BeautifulSoup
import streamlit as st

# url = 'https://www.python.org/'
url='https://www.technolife.com/category/mobile/mobile-phone'
response=requests.get(url)

soup=BeautifulSoup(response.text,'html.parser')
# print(soup)
# latest_news=soup.find('div',attrs={'class':"medium-widget blog-widget"})
# print(latest_news)

# titles=latest_news.find_all('a')

# dates=latest_news.find_all('time')

# for title in titles:
#     print(title.get_text())
#     print(title.get_text('href'))
#     print('-'*50)

# for date in dates:
#     print(date.get_text())
#     print('-'*50)

# latest_news=soup.find('div',attrs={'class':"medium-widget applications-widget last"})
# titles=latest_news.find_all('h2')
# x2=latest_news.find_all('p')
# x3=latest_news.find_all('ul')

# for title in titles:
#     print(title.get_text())
#     print(title.get_text('href'))
#     print('-'*50)

# for title in x2:
#     print(title.get_text())
#     print(title.get_text('href'))
#     print('-'*50)

# for title in x3:
#     print(title.get_text())
#     print(title.get_text('href'))
#     print('-'*50)


# titels_event=soup.select('div.medium-widget.event-widget.last ul.menu a')
# dates_event=soup.select('div.medium-widget.event-widget.last ul.menu time')
cards=soup.select('section.relative.w-full')
description=cards.soup.find_all('p.text-review_content._d.mb-3.overflow-hidden.2md' \
':mb-6.max-h-[395px].2md:max-h-[775px]').text.strip()
print(description)

# for i in range(len(description)):
#     print(description[i].get_text())
#     # print(dates_event[i].get_text())
#     print('-'*50)
# print(latest_news)













