import numpy as np
import os
import json
import csv
import sys
import datetime 



def getDataFromTableByColumns(cur, table_name, columns, num = -1):
    sql = 'select ' + ','.join(columns)
    sql = sql + ' from ' + table_name
    if num != -1:
        sql = sql +  ' limit ' + str(num)

    cur.execute(sql)
    data = cur.fetchall()
    datalist = [list(d) for d in data]
    return datalist

def full_date_conversion(date_str):
    str_format = "%d-%b-%Y %H:%M%p"
    return datetime.datetime.strptime(date_str, str_format)

def changeDateFormat(date_str):
    date_obj = full_date_conversion(date_str)
    return date_obj.strftime("%Y-%m-%d, %H:%M:%S")

def write_csv(data, path):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(data)
    print('write to', path)


def write_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f)
    print('write to', path)

def read_json(path):
    data = []
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print('read from', path)
    return data


def read_file(path):
    rows = []
    with open(path, 'r', encoding='utf-8') as f:
        rows = [r.strip() for r in f.readlines()]
    return rows

def read_csv(path):
    data = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for i in reader:
            data.append(i)
    print('read from', path)
    return data

def write_csv(data, path):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(data)
    print('write to', path)

def with_weight(m1, m2, w1):
  m1 = np.array(m1)
  m2 = np.array(m2)
  return m1 * w1 + m2 * (1 - w1)

# "31-Oct-2020 11:37PM"
def date_conversion(date):
    months = {'Jan':1, 'Feb':2, 'Mar':3, 'Apr':4, 'May':5, 'Jun':6, 'Jul':7,
                    'Aug':8, 'Sep':9, 'Oct':10, 'Nov':11, 'Dec':12}
    day, month, year = date.split('-')
    day = int(day)
    month = months[month]
    year = int(year[:4])
    return datetime.datetime(year, month, day)




def slice_matrix(matrix, n):
    sub_matrix = np.zeros((n, n))

    for i in range(n):
        for j in range(n):
            sub_matrix[i][j] = matrix[i][j]

    return sub_matrix.tolist()



if __name__ == '__main__':
    a = "31-Oct-2020 11:37PM"
    print(full_date_conversion(a))






if __name__ == '__main__':
    a = "31-Oct-2020 11:37PM"
    print(changeDateFormat(a))