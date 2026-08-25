import requests
import sqlite3
from bs4 import BeautifulSoup
import Func_to_search

def mobile_detailes_saving(url):
        #------------------------------------------------------------------------
        # url = "https://www.technolife.com/product-149347/%DA%AF%D9%88%D8%B4%DB%8C-%D9%85%D9%88%D8%A8%D8%A7%D9%8A%D9%84-%D8%B3%D8%A7%D9%85%D8%B3%D9%88%D9%86%DA%AF-%D9%85%D8%AF%D9%84-galaxy-a07-4g-%D8%B8%D8%B1%D9%81%DB%8C%D8%AA-64-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA-%D8%B1%D9%85-4-%DA%AF%DB%8C%DA%AF%D8%A7%D8%A8%D8%A7%DB%8C%D8%AA"

        headers = {'User-Agent': 'Mozilla/5.0 (Windows pro 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')

        #--------------------------------------------------------------------------
        header = soup.find('h1')
        if header:
            header = header.text.strip()
            company=header.split()
            company=company[2]
        else:
            header = None
            company= None
        
        pol = soup.select_one('div.review_content._d') 
        if pol:
            pol=pol.find_all('p')
            if len(pol)>1:
                pol=pol[1] 
            else:
                 pol=pol[0]
            pol = pol.text.strip()
        else:
            pol = None
        #------------------------------------------------------------------------
        def export_title(title):
            return title.find_all('p')[0].text.strip()
            
        def export_value(value):
            return value.find_all('p')[1].text.strip()
        #------------------------------------------------------------------------
        Specifications=soup.select('li.mb-1\\.5.last\\:mb-0.lg\\:mb-2\\.5')

        export_title_list=[]
        export_value_list=[]
        for i in range(len(Specifications)):
            export_title_list.append(export_title(Specifications[i]))
            export_value_list.append(export_value(Specifications[i]))


        def search_key(key):
             output=None
             for i in range(len(export_title_list)):
                  if key.lower() in export_title_list[i].lower():
                       output=i
             return output

        def search_key_exact(key):
                     output=None
                     for i in range(len(export_title_list)):
                          if key.lower()==export_title_list[i].lower():
                               output=i
                     return output
                       
        
        cpu_index=search_key("cpu")
        if cpu_index==0:
                cpu_value=export_value_list[cpu_index]
        else:
                cpu_value=None

        gpu_index=search_key("gpu")
        gpu_value=export_value_list[gpu_index] if gpu_index else None

        water_index=search_key("مقاومت")
        water_value=export_value_list[water_index] if water_index else None

        hard_index=search_key("Storage")
        hard_value=export_value_list[hard_index] if hard_index else None

        ram_index=search_key("RAM")
        ram_value=export_value_list[ram_index] if ram_index else None

        display_index=search_key("نوع صفحه نمایش")
        display_value=export_value_list[display_index] if display_index else None

        displayNit_index=search_key("روشنایی")
        displayNit_value=export_value_list[displayNit_index] if displayNit_index else None

        displayRate_index=search_key("نرخ تازه‌ سازی")
        displayRate_value=export_value_list[displayRate_index] if displayRate_index else None

        camera_index=search_key_exact("دوربین پشت :")
        camera_value=export_value_list[camera_index] if camera_index else None

        camera_level_index=search_key_exact("مشخصات دوربین واید :")
        camera_level_value=export_value_list[camera_level_index] if camera_level_index else None

        network_index=search_key("شبکه اینترنت")
        network_value=export_value_list[network_index] if network_index else None

        dimensions_index=search_key("ابعاد")
        dimensions_value=export_value_list[dimensions_index] if dimensions_index else None

        battery_index=search_key("ظرفیت باتری")
        battery_value=export_value_list[battery_index] if battery_index else None

        charger_index=search_key("شارژ سریع")
        charger_value=export_value_list[charger_index] if charger_index else None
        #--------------------------------------------------------------------------

        user_rating=soup.select_one('div.flex.min-h-max')
        user_rating=user_rating.find('span')
        if user_rating:
            user_rating=user_rating.text.strip()
        else:
            user_rating=None
        #--------------------------------------------------------------------------
        conn = sqlite3.connect("products_complete3.db")
        cursor = conn.cursor()

        # ایجاد جدول
        query = f''' CREATE TABLE IF NOT EXISTS products
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
        header TEXT,company TEXT,
        pol TEXT,cpu_title TEXT,gpu_title TEXT,water TEXT,displayNit TEXT,
        displayRate TEXT,dimensions TEXT,hard_title TEXT,
        ram_title TEXT,display_title TEXT,camera_title TEXT,camera_level_title TEXT,
        network_title TEXT,battery_title TEXT,charger_title TEXT,
        user_rating TEXT
        )
        '''
        cursor.execute(query)
        conn.commit()

        # درج در دیتابیس
        query = '''INSERT INTO products(header, pol,company,cpu_title,gpu_title,water,
        displayNit,displayRate,dimensions,hard_title
        ,ram_title,display_title,camera_title,camera_level_title,network_title,
            battery_title,charger_title,user_rating) VALUES(?,?,?,?,?,?, ?,?,?,?, ?,?,?,?,?,?,?,?)'''
        cursor.execute(query, (header, pol,company,cpu_value,gpu_value,water_value,displayNit_value
                               ,displayRate_value,dimensions_value,
                            hard_value,ram_value,display_value,camera_value,camera_level_value,
                            network_value,battery_value,charger_value,user_rating))
        conn.commit()

        conn.close()

if __name__=="__main__":
    for i in range(0,300):
            url=Func_to_search.select_link_record(i)
            mobile_detailes_saving(url)
    
    print(f"All {i+1} Mobile Records Data Saved Successfully.")