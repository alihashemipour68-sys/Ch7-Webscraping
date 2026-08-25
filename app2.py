from bs4 import BeautifulSoup

html="""<a href="/product-1">P1</a><a href="/login">L</a><img src="a.jpg"><img src="b.png"><div class="phone samsung"></div>"""

soup=BeautifulSoup(html,"html.parser")

print(soup.select("a"))
print(soup.select("a[href]"))
print(soup.select("a[href='/login']"))
print(soup.select("a[href^='/product-']"))
print(soup.select("a[href*='/product-']"))
print(soup.select("img[src$='.jpg']"))
print(soup.select("div.phone.samsung"))

