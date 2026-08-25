import sqlite3

DB_NAME = 'products3.db'
def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.close()


def selest_all_records():
    query='SELECT * FROM products'
    conn=sqlite3.connect(DB_NAME)
    cursor=conn.cursor()
    rows=cursor.execute(query).fetchall()
    conn.close
    return rows

def select_link_record(mobile_id):
    return selest_all_records()[mobile_id][4]

def serach_by_name(name):
    list_all=selest_all_records()
    list_name=[]
    for i in range(len(list_all)):
        if name.lower() in list_all[i][1].lower():
            list_name.append(list_all[i])
    return list_name
            
