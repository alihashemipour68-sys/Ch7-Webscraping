import requests
import sqlite3

from bs4 import BeautifulSoup

url="https://www.technolife.com/product-149347/%DA%AF%D9%88%D8%B4%DB%8C-%D9%85%D9%88%D8%A8%D8%A7%D9%8A%D9%84-%D8%B3%D8%A7%D9%85%D8%B3%D9%88%D9%86%DA%AF-%D9%85%D8%AF%D9%84-galaxy-a07-4g-%D8%B8%D8%B1%D9%81%DB%8C%D8%AA-64-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA-%D8%B1%D9%85-4-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA"

response=requests.get(url)

soup=BeautifulSoup(response.text,'html.parser')

conn=sqlite3.connect("products.db")

cursor=conn.cursor()

query=''' CREATE TABLE IF NOT EXISTS products
 (id INTEGER PRIMARY KEY AUTOINCREMENT,
 header TEXT,
 pol TEXT,
 image TEXT,
 link TEXT)
'''

cursor.execute(query)
conn.commit()

# print(soup)
# print('DB CREATED')
# print('Table CREATED')

cards=soup.select('div.review_content')

print(len(cards))
# print(cards)



for card in cards:
    header=card.find('h1').text.strip()
    if header==None:
        continue
    pol=card.select_one('p').text.strip()
    if pol==None:
       continue
    
    image='https://www.technolife.com'+card.select_one("a[href^='/product-'] img").get('src')
    link='https://www.technolife.com'+card.select_one("a[href^='/product-']").get('href')

    query='''
INSERT INTO products(header,pol,image,link)
VALUES(?, ?, ?, ?)

    '''
    cursor.execute(query,(header,pol,image,link))
    conn.commit()
    # print(name)
    # print(pol)
    # print(image)
    # print(link)

conn.close()
print('DONE')
