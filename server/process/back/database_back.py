# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-05-09 10:15:59
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-02-07 11:14:00

import pymysql
import time
import math
import json
import numpy as np
import os
import datetime, time
from util import read_json, with_weight, date_conversion, write_json, read_csv, slice_matrix, write_csv, read_file
from sentence_transformers import SentenceTransformer
from metrics import cal_distance_matrix, add_vector, vector_divide_num, cal_vector_dis, cal_ave_date
from algorithm import hierarchical_clustering, hierarchical_clustering_spectral, setLeafToNode, setLeafAncestors, setEntitiesToNode

from keywords import extractKeyowrdsWithoutEntity, cal_keywords, aggregate_keywords, split_words_from_text, getkeywordsFromText, splitTextSegements, splitTextSegementsSentence, splitTextIntoSentences, entity_recognition, refineEntity
# mysql -u shuai.chen -p log in in terminal 


from mysql_table import * 

conn = pymysql.connect(host='192.168.10.9', db='news_bias', user = 'shuai.chen', password = 'q1w2e3r4')

entity2entity = read_json('./entity/entity.json')


def getContentVector(model, text):
  paragraphs = text.split('\n')
  vectors = []
  for p in paragraphs:
    p = p.strip()
    if p!= '':
      t_p = np.array(model.encode(p).tolist())
      # print(t_p[0])
      vectors.append(t_p)

  t_v = np.zeros(len(t_p))

  for v in vectors:
    t_v = t_v + v

  return t_v / len(vectors)





def addContentVector(dataset):
  ## 不能直接把长文本加入。。。。不支持。。
  # 变成一个段落、段落加入
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews" + '_clean'
  header = getTableColumns(cur, table_name)
  print('header', header)
  content_index = header.index('content')
  id_index = header.index('id')
  column_name = 'content_vector'
  if column_name in header:
    removeColumn(cur, table_name, column_name)
  insertColumn(cur, table_name, column_name, 'longtext', '[]')

  table_columns = ['id', 'content']

  data = getDataFromTableByColumns(cur, table_name, table_columns, -1)

  model = SentenceTransformer('all-MiniLM-L6-v2')

  for i, d in enumerate(data):
    print(i)
    vector = json.dumps(getContentVector(model, d[1]).tolist())
    # vector = json.dumps(model.encode(d[1]).tolist())
    sql = "UPDATE " + table_name + " SET content_vector = %(vector)s WHERE id = %(id)s"
    cur.execute(sql, {'vector': vector, 'id': d[0]})
  cur.close()
  conn.commit()

def addHeadLineVector(dataset):
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews" + '_clean'
  header = getTableColumns(cur, table_name)
  print('header', header)
  headline_index = header.index('headline')
  id_index = header.index('id')
  column_name = 'headline_vector'
  if column_name in header:
    removeColumn(cur, table_name, column_name)
  insertColumn(cur, table_name, column_name, 'longtext', '[]')

  table_columns = ['id', 'headline']

  data = getDataFromTableByColumns(cur, table_name, table_columns, -1)

  model = SentenceTransformer('all-MiniLM-L6-v2')

  for i, d in enumerate(data):
    print(i)
    vector = json.dumps(model.encode(d[1]).tolist())
    sql = "UPDATE " + table_name + " SET headline_vector = %(vector)s WHERE id = %(id)s"
    cur.execute(sql, {'vector': vector, 'id': d[0]})
  cur.close()
  conn.commit()




def createOtherInfoTable(dataset):
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews"
  table_name = table_name + '_clean_other_info'
  cur.execute("drop table if exists %s" % table_name)
  create_sql = '''CREATE TABLE IF NOT EXISTS ''' + table_name + '''(
  id VARCHAR(255) PRIMARY KEY, info longtext)'''
  cur.execute(create_sql)
  cur.close()
  conn.commit()


def addEntity(dataset):
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews" + '_clean'
  header = getTableColumns(cur, table_name)
  print('header', header)
  content_index = header.index('content')
  id_index = header.index('id')
  column_name = 'entities'
  if column_name in header:
    removeColumn(cur, table_name, column_name)
  insertColumn(cur, table_name, column_name, 'longtext', '[]')

  table_columns = ['id', 'content']

  data = getDataFromTableByColumns(cur, table_name, table_columns, -1)

  for i, d in enumerate(data):
    print(i)
    entities = str(json.dumps(entity_recognition(d[1])))
    sql = "UPDATE " + table_name + " SET entities = %(entities)s WHERE id = %(id)s"
    cur.execute(sql, {'entities': entities, 'id': d[0]})
  cur.close()
  conn.commit()

def refineEntitiesInTable(dataset):
  cur = conn.cursor()
  table_name = dataset + "_cnn_foxnews" + '_clean'
  table_columns = ['id', 'entities'] 
  data = getDataFromTableByColumns(cur, table_name, table_columns, -1) 

  for i, d in enumerate(data):
    print(i)
    entities = json.loads(d[1])
    for e, type in entities:

    sql = "UPDATE " + table_name + " SET entities = %(entities)s WHERE id = %(id)s"
    cur.execute(sql, {'entities': entities, 'id': d[0]})
  cur.close()
  conn.commit()

def summarizeEntities(dataset):
  cur = conn.cursor()
  read_table_name = dataset + "_cnn_foxnews_clean" 
  write_table_name = read_table_name + '_other_info'
  table_columns = ['source', 'entities'] # 一篇文章只记录entity 一次  
  data = getDataFromTableByColumns(cur, read_table_name, table_columns, -1)

  source_type_entities = {'cnn': {}, 'foxnews': {}}

  for i, d in enumerate(data):
    s = d[0]
    o_entities = json.loads(d[1])
    entities = []
    dict_entities = {}
    for e, type in o_entities:
      # e = refineEntity(e)
      if not e in dict_entities:
        dict_entities[e] = 0
        entities.append([e, type])

      dict_entities[e] += 1

    # 一篇文章出现多次的实体，只计算一次
    
    for e, type in entities:
      if type in source_type_entities[s]:
          if e in source_type_entities[s][type]:
              source_type_entities[s][type][e] += 1
          else:
              source_type_entities[s][type][e] = 1
      else:
          source_type_entities[s][type] = {}
          source_type_entities[s][type][e] = 1



  def getTop(type_entities):
    output = {}
    for type in type_entities:
        entities = type_entities[type]
        entities = sorted(entities.items(), key=lambda x:x[1], reverse=True)
        output[type] = []
        for e in entities[0: 40]:
            output[type].append([e[0], e[1]])

    return output


  source1_entities = getTop(source_type_entities['cnn'])
  source2_entities = getTop(source_type_entities['foxnews'])

  # print(source1_entities, source2_entities)
  
  info_id = "top_entities"
  info = json.dumps({'cnn': source1_entities, 'foxnews': source2_entities})

  sql = 'replace into ' + write_table_name + " values (%(id)s, %(data)s)"
  cur.execute(sql, {'id': info_id, 'data': info })
  cur.close()
  conn.commit()


# 统计每一天每个媒体文章的数量

def summarizeTimeInformation(dataset):
  cur = conn.cursor()
  read_table_name = dataset + "_cnn_foxnews_clean" 
  table_columns = ['source', 'date', 'content_vector']
  data = getDataFromTableByColumns(cur, read_table_name, table_columns, -1)

  write_json({'data': data}, '../data/' + dataset + '/' + 'cal_time.json')
  
  data = read_json('../data/' + dataset + '/cal_time.json')['data']
  min_day = datetime.datetime.strptime("2030-10-01", "%Y-%m-%d")
  max_day = datetime.datetime.strptime("2000-10-01", "%Y-%m-%d")

  for item in data:
    item[1] = date_conversion(item[1])
    item[2] = json.loads(item[2])
    max_day = max(max_day, item[1])
    min_day = min(min_day, item[1])

  delta_days = (max_day - min_day).days
  print('first day', min_day.strftime("%Y-%m-%d"))
  print('last day', max_day.strftime("%Y-%m-%d"))

  print('delta_days', delta_days)

  # return

  vector_len = len(data[0][2])

  time_slots_articles = [[] for i in range(0, delta_days + 1)]
  start_day = min_day
  for item in data:
    d = (item[1] - start_day).days
    time_slots_articles[d].append(item)

  time_slots_info = []

  source1_name = 'cnn'


  # return 
  index = 0
  for articles in time_slots_articles:
    source1_num = 0
    source2_num = 0
    source1_vector = [ 0 for i in range(vector_len) ]
    source2_vector = [ 0 for i in range(vector_len) ]
    # index = index + 1
    # if index > 0:
    #   break
    for a in articles:
      if a[0] == source1_name:
        source1_num += 1
        source1_vector = add_vector(source1_vector, a[2])
      else:
        source2_num += 1
        source2_vector = add_vector(source2_vector, a[2])

    source1_vector = vector_divide_num(source1_vector, source1_num)
    source2_vector = vector_divide_num(source2_vector, source2_num)
    dis = cal_vector_dis(source1_vector, source2_vector)

    time_slots_info.append({'source1_num': source1_num, 'source2_num': source2_num, 'source1_vector': source1_vector, 'source2_vector': source2_vector})

    # print(source1_num, source2_num)
    # 
  time_info = {'start_date': min_day.strftime("%Y-%m-%d"), 'time_slots': time_slots_info}

  output_folder = "../data/" + dataset
  write_json(time_info, output_folder + '/time_info.json')

def addDistanceMatrix(dataset, w, w1, w2):
  cur = conn.cursor()
  read_table_name = dataset + "_cnn_foxnews_clean" 
  write_table_name = read_table_name + '_other_info'
  table_columns = ['id', 'date', 'entities', 'content_vector', 'headline_vector'] 
  data = getDataFromTableByColumns(cur, read_table_name, table_columns, -1)
  for i in range(len(data)):
    data[i][2] = json.loads(data[i][2])
    data[i][3] = json.loads(data[i][3])
    data[i][4] = json.loads(data[i][4])
  matrix = cal_distance_matrix(data, table_columns, w, w1, w2)
  matrix_index2news_id = {}
  for i in range(len(data)):
    matrix_index2news_id[i] = data[i][0]

  info_id = dataset + '_distance_matrix_cnn_foxnews_w_' + str(w) + '_w1_' + str(w1) + '_w2_' + str(w2)
  info = json.dumps({'matrix': matrix, 'matrix_index2news_id': matrix_index2news_id})

  print('calculation done')

  output_folder = "../data/" + dataset + '/matrix/'

  if not os.path.exists(output_folder):
    os.mkdir(output_folder)

  write_json({'matrix': matrix, 'matrix_index2news_id': matrix_index2news_id}, output_folder + 'matrix.json')


def saveVectorInfo(dataset):
  cur = conn.cursor()
  read_table_name = dataset + "_cnn_foxnews_clean" 
  write_table_name = read_table_name + '_other_info'
  table_columns = ['id', 'date', 'entities', 'content_vector', 'headline_vector']
  data = getDataFromTableByColumns(cur, read_table_name, table_columns, -1)
  id2vector = {}
  for i in range(len(data)):
    id2vector[data[i][0]] = data[i]

  output_folder = "../data/" + dataset + '/vector/'
  if not os.path.exists(output_folder):
    os.mkdir(output_folder)

  write_json(id2vector, output_folder + 'id2vector.json')




  # sql = 'replace into ' + write_table_name + " values (%(id)s, %(data)s)"
  # cur.execute(sql, {'id': info_id, 'data': info })
  # cur.close()
  # conn.commit()

def saveLocalFile(dataset, w, w1, w2):
  cur = conn.cursor()
  read_table_name = dataset + "_cnn_foxnews_clean" 
  table_columns = ['id', 'source', 'headline' ,'content', 'content_vector', 'entities', 'date'] 
  data = getDataFromTableByColumns(cur, read_table_name, table_columns, -1)
  output_folder = "../data/" + dataset
  # print(len(data))
  if not os.path.exists(output_folder):
    os.mkdir(output_folder)

  write_json({'news_array': data}, output_folder + '/news_info.json')





def saveEntityInfo(dataset):
  cur = conn.cursor()
  read_table_name = dataset + "_cnn_foxnews_clean"  + "_other_info"
  info_id = 'top_entities'
  sql = 'select info from ' + read_table_name + ' where id = %(id)s' 
  cur.execute(sql, {'id': info_id})
  data = json.loads(cur.fetchall()[0][0])
  output_folder = "../data/" + dataset + "/entities/"
  # print(len(data))
  if not os.path.exists(output_folder):
    os.mkdir(output_folder)
  write_json(data, output_folder + '/entities_info.json')



def summarizeKeywords(dataset, source1):
  input_folder = "../data/" + dataset
  news_array = read_json(input_folder + '/' + "news_info.json")['news_array']
  title_keywords = []
  stopwords = set(read_json('./stopwords/stopwords.json'))
  stopwords2 = set(read_file('./stopwords/'+ dataset + '_stopwords'))
  content_keywords = []
  # ['id', 'source', 'headline' ,'content', 'content_vector', 'entities', 'date'] 
  words_fre = {}
  for news in news_array:
    title_keywords = title_keywords + split_words_from_text(news[2], stopwords, stopwords2)
    # 每篇文章的词，出现只统计一次
    words = split_words_from_text(news[3], stopwords, stopwords2)
    index = 1
    if news[1] != source1:
      index = 2


    o_entities = json.loads(news[5])
    entities = []
    entities_words = []

    for e in o_entities:
      if e[1] == 'PERSON' or e[1] == 'GPE':
        entities.append(refineEntity(e[0]))
        entities_words = entities_words + e[0].split(' ')


    for w in words:
      # 避免，关键词和实体重复计算
      if w in entities_words:
        continue
      if not w in words_fre:
        words_fre[w] = [w, 0 , 0]
      words_fre[w][index] += 1
    # 太多识别不对的地方，有的地方，会把trump不认为是人。。。
    for e in set(entities):
      # e = refineEntity(e)
      if not e in words_fre:
        words_fre[e] = [e, 0, 0]
      words_fre[e][index] += 1

    content_keywords = content_keywords + words




  top_title_keywords = aggregate_keywords(title_keywords)
  top_content_keywords = aggregate_keywords(content_keywords)

  output_folder = "../data/" + dataset + "/"
  if not os.path.exists(output_folder):
    os.mkdir(output_folder)

  if not os.path.exists(output_folder + 'words'):
    os.mkdir(output_folder + 'words')
  write_json(top_title_keywords, output_folder + '/words/title_keywords.json')
  write_json(top_content_keywords, output_folder + '/words/content_keywords.json')
  write_json(words_fre, output_folder + '/words/words_fre.json')

  csv_array = [['source', 'date', 'headline', 'content']]

  for news in news_array:
    csv_array.append([news[1], news[6], news[2], news[3]])

  if not os.path.exists(output_folder + 'news_clean'):
    os.mkdir(output_folder + 'news_clean')


  write_csv(csv_array, output_folder + '/news_clean/all.csv')








def addHierarchicalClustering(dataset, w, w1, w2):
  # cur = conn.cursor()
  # read_table_name = dataset + "_cnn_foxnews_clean_other_info" 
  # write_table_name = read_table_name
  # info_id = dataset + '_distance_matrix_cnn_foxnews_w_' + str(w) + '_w1_' + str(w1) + '_w2_' + str(w2)

  # sql = 'select info from ' + read_table_name + ' where id = %(id)s'
  # cur.execute(sql, {'id': info_id })
  # data = cur.fetchone()[0]
  # # print(data[0])
  # matrix_info = json.loads(data)
  
  source1 = 'cnn'
  source2 = 'foxnews'
  
  matrix_path = "../data/" + dataset + '/matrix/matrix.json'
  matrix_info = read_json(matrix_path)
  matrix = matrix_info['matrix']
  matrix_index2news_id = matrix_info['matrix_index2news_id']

  # print(matrix_index2news_id['0'])

  # return 

  news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
  id2info = {}
  vector_len = len(json.loads(news_array[0][4]))
  # 从标题获取关键词
  # 从内容提取关键词
  for news in news_array:
    id2info[news[0]] = {'source': news[1], 'content_vector': np.array(json.loads(news[4])).ravel()
    , 'entities': json.loads(news[5]), 'date': news[6]}

  print('news_done')
  # id, source, content
  # print(id2info[news_array[0][0]]['content_vector'])
  # return 


  c_num = 6

  r_c_num = 4
  print('elements number', len(matrix[0]))
 
  const_min = math.floor(math.sqrt(len(matrix[0])) / 2)
  print('min cluster size', const_min)
  # tree = hierarchical_clustering(matrix, const_min)
  # 聚类数量，自动判定
  tree = hierarchical_clustering_spectral(matrix, const_min, r_c_num, c_num)
  output_folder = "../data/" + dataset
  if not os.path.exists(output_folder):
    os.mkdir(output_folder)

  parent = {}

  def goTree(node):
    node['cnn_num'] = 0
    node['foxnews_num'] = 0
    node['vector'] = np.zeros((1, vector_len))
    node['cnn_vector'] = np.zeros((1, vector_len))
    node['foxnews_vector'] = np.zeros((1, vector_len))
    words_info = {}
    date_array = []
    for i in range(len(node['articles'])):
      node['articles'][i] = matrix_index2news_id[str(node['articles'][i])]
      date_array.append(id2info[node['articles'][i]]['date'])
      if id2info[node['articles'][i]]['source'] == source1:
        node['cnn_num'] += 1
        node['cnn_vector'] = node['cnn_vector'] + id2info[node['articles'][i]]['content_vector']
      else:
        node['foxnews_num'] += 1
        node['foxnews_vector'] = node['foxnews_vector'] + id2info[node['articles'][i]]['content_vector']

      _source = id2info[node['articles'][i]]['source']
      # _words = id2info[node['articles'][i]]['words']
      # for _word in _words:
      #   if not _word in words_info:
      #     words_info[_word] = [0, 0]
      #   if _source == source1:
      #     words_info[_word][0] += 1
      #   else:
      #     words_info[_word][1] += 1
      node['vector'] = node['vector'] + id2info[node['articles'][i]]['content_vector']

    node['ave_date'] = cal_ave_date(date_array)
    # node['words'] = words_fre_cal(words_info)
    node['vector'] = (node['vector'] / len(node['articles'])).tolist()[0]
    if node['cnn_num'] != 0:
      node['cnn_vector'] = (node['cnn_vector'] / node['cnn_num']).tolist()[0]
    else:
      node['cnn_vector'] = node['cnn_vector'].tolist()[0]

    if node['foxnews_num'] != 0:
      node['foxnews_vector'] = (node['foxnews_vector'] / node['foxnews_num']).tolist()[0]
    else:
      node['foxnews_vector'] = node['foxnews_vector'].tolist()[0]

    if 'children' in node:
      for child in node['children']:
        parent[child['id']] = node['id']
        goTree(child)
    else:
      entity_info = {}
      for i in range(len(node['articles'])):
        _source = id2info[node['articles'][i]]['source']
        entities = id2info[node['articles'][i]]['entities']
        for e in entities:
          if not e[0] in entity_info:
            entity_info[e[0]] = [0, 0]
          if _source == source1:
            entity_info[e[0]][0] += 1
          else:
            entity_info[e[0]][1] += 1
      node['entities'] = entity_info

  goTree(tree)

  setLeafToNode(tree)

  setLeafAncestors(tree, parent, tree['id'])

  setEntitiesToNode(tree)

  write_json({'tree': tree}, output_folder + '/clustering_min_node_size_' + str(const_min) + '_cnum_'+ str(r_c_num) + '_' + str(c_num) +'.json')




def calculateKeywords(dataset, file):
  source1 = 'cnn'
  source2 = 'foxnews'

  stopwords = set(read_json('./stopwords/stopwords.json'))
  stopwords2 = set(read_file('./stopwords/debate_stopwords'))

  tree = read_json(file)['tree']
  news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
  id2info = {}
  for news in news_array:
    id2info[news[0]] = {'source': news[1], 'words': extractKeyowrdsWithoutEntity(news[3], stopwords, stopwords2)}

  cal_keywords(tree, id2info, source1, source2)

  write_json({'tree': tree}, file)


def setKeywords(dataset, file):
  # 给每篇文章手动设定关键词
  source1 = 'cnn'
  source2 = 'foxnews'

  keywords = read_file('./keywords/' + dataset)

  tree = read_json(file)['tree']
  news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
  id2info = {}
  for news in news_array:
    id2info[news[0]] = {'source': news[1], 'words': getkeywordsFromText(news[3], keywords)}

  cal_keywords(tree, id2info, source1, source2)

  write_json({'tree': tree}, file)

  # 在实体信息里面也加入关键词

  entities_info = read_json("../data/" + dataset + "/entities/entities_info.json")

  words = tree['words']

  entities_info[source1]['KEYWORDS'] = []
  entities_info[source2]['KEYWORDS'] = []

  for word in words:
    w = word[0]
    a = word[1]
    b = word[2]
    entities_info[source1]['KEYWORDS'].append([w, a])
    entities_info[source2]['KEYWORDS'].append([w, b])

  write_json(entities_info, "../data/" + dataset + "/entities/entities_info.json")



def saveArticleInfo(dataset):
  news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
  id2info = {}

  keywords = read_file('./keywords/' + dataset)

  def getEntity(array):
    entities = {'Person': [], 'Location': []}
    for a in array:
      if a[0] == 'd-calif.':
        continue
      if a[1] == 'PERSON':
        entities['Person'].append(a[0])
      if a[1] == 'GPE':
        entities['Location'].append(a[0])
    return entities

  # table_columns = ['id', 'source', 'headline' ,'content', 'content_vector', 'entities', 'date'] 
  for news in news_array:
    # a = [a[0] for a in json.loads(news[5])]
    a = getEntity(json.loads(news[5]))
    words = getkeywordsFromText(news[3], keywords)
    # id, source, headline, 'content', 'entities', 'words', 'date'
    id2info[news[0]] = [news[0], news[1], news[2], splitTextIntoSentences(news[3]), a, words, news[6]]


  #vector 不需要保留那么多为数

  write_json(id2info, "../data/" + dataset + "/id2articles.json")





def refineArticleInfo(dataset):
  # 识别的实体修正，同时添加去除掉实体的句子
  id2articles = read_json("../data/" + dataset + "/id2articles.json")

  for _id in id2articles:
    article = id2articles[_id]
    # id, source, headline, 'content', 'entities', 'words', 'date'
    sentences = article[3]
    new_sentences = []
    eee_words = []
    for tp in article[4]:
      entities = article[4][tp]
      for e in entities:
        ee = e.split(' ')
        for eee in ee:
          eee_words.append(eee)


    for s in sentences:
      s = s.lower()
      s_words = s.split(' ')
      new_s = []
      for word in s_words:
        if not word in eee_words:
          new_s.append(word)
      new_sentences.append(' '.join(new_s))
    id2articles[_id].append(new_sentences)

    for tp in article[4]:
      entities = article[4][tp]
      for i in range(len(entities)):
        article[4][tp][i] = refineEntity(entities[i])

  write_json(id2articles, "../data/" + dataset + "/id2articles_refine.json")




def splitArticles(dataset):
  news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
  id2paragraphs_info = {}
  # table_columns = ['id', 'source', 'headline' ,'content', 'content_vector', 'entities', 'date'] 
  for news in news_array:
    id2paragraphs_info[news[0]] = splitTextSegementsSentence(news[3])

  # 不能把所有实体都去掉，那句子就没内容了

  write_json(id2paragraphs_info, "../data/" + dataset + "/id2article_segements.json")











# REPLACE 使用插入 替换掉重复的元素

# 在前端设置异步获取后台的文本信息


# writeOriginalData2Remote('capitolattack')

# addEntity('capitolattack')
# addHeadLineVector('capitolattack')

# addContentVector('capitolattack')

# createOtherInfoTable('capitolattack')
# # 
# 

# summarizeEntities('debate')
# 
# summarizeTimeInformation('debate')
# addDistanceMatrix('capitolattack', 0.3, 0.25, 0.25)
# saveLocalFile('capitolattack', 0.3, 0.25, 0.25)
# saveEntityInfo('debate')

# addHierarchicalClustering('debate', 0.3, 0.25, 0.25)
# summarizeKeywords('debate', 'cnn')


# ========
file = "clustering_min_node_size_21_cnum_4_6.json"
output_folder = "../data/debate"
setKeywords('debate', output_folder + '/' + file)
# saveArticleInfo('debate')
# refineArticleInfo('debate')
# =======



# saveVectorInfo('debate')

# splitArticles('debate')



# 关键词单复数，去掉
# 
# 新的数据处理不用该cnn, foxnews，最后可视化的时候替换一下
# 