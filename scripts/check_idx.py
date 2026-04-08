import pymysql
conn = pymysql.connect(host='localhost', port=3307, user='root', password='', database='parcel_tracking')
cur = conn.cursor()
cur.execute('SHOW INDEX FROM parcels')
rows = cur.fetchall()
conn.close()
with open('tmp_idx.txt', 'w') as f:
    f.write('KEY_NAME|COLUMN|UNIQUE?\n')
    for r in rows:
        f.write(f"{r[2]}|{r[4]}|{'YES' if r[1]==0 else 'no'}\n")
print('done')
