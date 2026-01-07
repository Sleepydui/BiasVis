import numpy as np
import os
import json
import csv
import sys
import datetime 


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