# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2023-02-07 10:35:38
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-02-07 10:40:06


import pymysql
import time
import math
import json
import numpy as np
import os
import datetime, time


def createTable(conn, data_name):
  cur = conn.cursor()
  # drop table table_name
  cur.execute("drop table if exists %s" % data_name)
  create_sql = '''CREATE TABLE IF NOT EXISTS ''' + data_name + '''(
  id INT PRIMARY KEY AUTO_INCREMENT, date VARCHAR(255), source VARCHAR(255), headline longtext, content longtext, url VARCHAR(255))'''
  cur.execute(create_sql)
  # cur.close()
  # conn.commit()
  return cur

def readTable(cur, table_name):
  cur.execute("select * from " + table_name + ' limit 1')
  results = cur.fetchall()
  for i in range(len(results)):
    for j in range(len(results[i])):
      print(results[i][j], end='\t')
    print('\n')

def writeOriginalData2Remote(conn, dataset):
  if dataset == 'debate':
      data_dir = '../data/debate'
      file1 = os.path.join(data_dir,'2020 United States presidential debates-CNN.csv')
      file2 = os.path.join(data_dir,'2020 United States presidential debates-Fox News.csv')
  elif dataset == 'capitolattack':
      data_dir = '../data/capitolattack'
      file1 = os.path.join(data_dir,'cnn.csv')
      file2 = os.path.join(data_dir,'foxnews.csv')
  table_name = dataset + '_cnn_foxnews'
  cur = createTable(conn, table_name)

  def write_data(file, news_source):
    data = read_csv(file)
    header = [s.lower() for s in data[0]]
    data = data[1:]
    keys = ['date', 'source', 'headline', 'content', 'url']
    values_type = ["%s", "%s", "%s", "%s", "%s"]
    insert_sql = "insert into " + table_name + "(" + ", ".join(keys) + ") " + "values" + "(" + ", ".join(values_type)  + ")"
    print(insert_sql)
    for row in data:
      values = []
      for key in keys:
        if key == 'source':
          row[header.index(key)] = news_source
        values.append(row[header.index(key)])
      cur.execute(insert_sql, values)

    readTable(cur, table_name)
  write_data(file1, 'cnn')
  write_data(file2, 'foxnews')
  getTableLength(cur, table_name)
  cur.close()
  conn.commit()
  # conn.close()


def cleanTable(conn, dataset):
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews"
  table_name_clean = table_name + '_clean'
  cur.execute("drop table if exists %s" % table_name_clean)
  create_sql = '''CREATE TABLE IF NOT EXISTS ''' + table_name_clean + '''(
  id INT PRIMARY KEY AUTO_INCREMENT, date VARCHAR(255), source VARCHAR(255), headline longtext, content longtext, url VARCHAR(255))'''
  cur.execute(create_sql)

  data, header = getDataFromTable(cur, table_name, -1)
  # print(data[0], header)
  print(header)
  url_index = header.index('url')
  source_index = header.index('source')
  content_index = header.index('content')
  clean_data = []
  mark = {}
  for d in data:
    if d[source_index] == 'cnn':
      if 'transcripts.cnn.com' in d[url_index]:
        continue
      if d[content_index].strip() == '':
        continue
      url = d[url_index].split('/')
      url = ''.join(url)
      # print(url)
      if url not in mark:
        mark[url] = 1
        clean_data.append(d)
    else:
      clean_data.append(d)

  # print(clean_data[0])
  # %s 替代符号，不是表示数据类型
  values_type = ["%s", "%s", "%s", "%s", "%s", "%s"]
  insert_sql = "insert into " + table_name_clean + " values" + "(" + ", ".join(values_type)  + ")"
  print(insert_sql)
  cur.executemany(insert_sql, clean_data)
  getTableLength(cur, table_name_clean)
  cur.close()
  conn.commit()


def deleteDataFromTable(conn, dataset):
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews_clean"
  table_columns = ['id', 'headline', 'url', 'content']
  data = getDataFromTableByColumns(cur, table_name, table_columns, -1)

  headline_dict = {}

  for i, d in enumerate(data):
    if d[1] in headline_dict:
      sql = "DELETE FROM " + table_name + " WHERE id = %(id)s"
      cur.execute(sql, {'id': d[0]})
      continue
    else:
      headline_dict[d[1]] = True
    if 'transcripts.cnn.com' in d[2]:
      sql = "DELETE FROM " + table_name + " WHERE id = %(id)s"
      cur.execute(sql, {'id': d[0]})
      continue
    if d[3].strip() == '':
      sql = "DELETE FROM " + table_name + " WHERE id = %(id)s"
      cur.execute(sql, {'id': d[0]})
      continue

  getTableLength(cur, table_name)
  cur.close()
  conn.commit()




def getDataFromTable(cur, table_name, num = -1):
  if num == -1:
    sql = "select * from " + table_name
  else:
    sql = "select * from " + table_name + ' limit ' + str(num)
  cur.execute(sql)
  data = cur.fetchall()
  datalist = [list(d) for d in data]
  header = [item[0] for item in cur.description]

  return datalist, header

def getDataFromTableByColumns(cur, table_name, columns, num = -1):
  sql = 'select ' + ','.join(columns)
  sql = sql + ' from ' + table_name
  if num != -1:
    sql = sql +  ' limit ' + str(num)

  cur.execute(sql)
  data = cur.fetchall()
  datalist = [list(d) for d in data]

  return datalist



def getTableColumns(cur, table_name):
  sql = "select * from " + table_name + ' limit 1'
  cur.execute(sql)
  # data = cur.fetchall()
  header = [item[0] for item in cur.description]
  # print(header)
  return header


def getTableLength(cur, table_name):
  sql = "select * from " + table_name
  print(cur.execute(sql))


def insertColumn(cur, table_name, col_name, value_type, default_value):
  sql = "alter table %s add column %s %s" % (table_name, col_name, value_type)
  cur.execute(sql)

def removeColumn(cur, table_name, column_name):
  # alter table 表名 drop column 列名
  sql = "alter table %s drop column %s" % (table_name, column_name)
  cur.execute(sql)
