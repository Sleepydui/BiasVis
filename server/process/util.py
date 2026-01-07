import numpy as np
import os
import json
import csv
import sys
import datetime 
import opencc



converter = opencc.OpenCC('t2s.json')


def fanti2simple(text):
    return converter.convert(text.strip())
def write_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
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
# 2022-12-29 18:48:00+08:00
# def date_conversion(date):
#     if '+' in date:
#         return datetime.datetime.strptime(date.split('+')[0], '%Y-%m-%d %H:%M:%S')
#     else:

#         months = {'Jan':1, 'Feb':2, 'Mar':3, 'Apr':4, 'May':5, 'Jun':6, 'Jul':7,
#                         'Aug':8, 'Sep':9, 'Oct':10, 'Nov':11, 'Dec':12}
#         day, month, year = date.split('-')
#         day = int(day)
#         month = months[month]
#         year = int(year[:4])
#         return datetime.datetime(year, month, day)


def date_conversion(date):
    return datetime.datetime.strptime(date.split('+')[0], '%Y-%m-%d %H:%M:%S')



def full_date_conversion(date_str):
    date_str = date_str[0:-2] + ' ' + date_str[-2:]
    # print(date_str)
    str_format = "%d-%b-%Y %I:%M %p"
    return datetime.datetime.strptime(date_str, str_format)


def slice_matrix(matrix, n):
    sub_matrix = np.zeros((n, n))

    for i in range(n):
        for j in range(n):
            sub_matrix[i][j] = matrix[i][j]

    return sub_matrix.tolist()



if __name__ == '__main__':
    a = "31-Oct-2020 11:37AM"
    print(full_date_conversion(a))



