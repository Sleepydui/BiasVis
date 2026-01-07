# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-07-06 14:26:57
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-07-06 14:48:02

import pymysql
conn = pymysql.connect(host='192.168.10.9', db='news_bias', user = 'shuai.chen', password = 'q1w2e3r4')
print('connect')

import json
from util import getDataFromTableByColumns, write_csv, changeDateFormat
from metric import cal_distance_matrix
import os


def readData(dataset, columns):
    table_name = dataset + "_cnn_foxnews_clean" 
    cur = conn.cursor()
    data = getDataFromTableByColumns(cur, table_name, columns, -1)
    date_index = columns.index('date')
    for d in data:
      d[date_index] = changeDateFormat(d[date_index])
    return data


dataset = "debate"
columns = ['id', 'source', 'headline' ,'content', 'date']
articles = readData(dataset, columns)

saved_data = [columns] + articles

file_path = './' + dataset + '/articles/' + 'all_data.csv'

write_csv(saved_data, file_path)



