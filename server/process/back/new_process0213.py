# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2023-02-11 19:36:09
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-02-13 15:09:17

import time
import math
import json
import numpy as np
import os
import datetime, time
from util import * 
import re
import string
from sentence_transformers import SentenceTransformer
from keywords import *
from metrics import * 
from algorithm import *

from topic_cal import *

import hashlib


def mergeData(dataset):
  if dataset == 'debate':
    data_dir = '../data/debate'
    file1 = os.path.join(data_dir,'2020 United States presidential debates-CNN.csv')
    file2 = os.path.join(data_dir,'2020 United States presidential debates-Fox News.csv')
  elif dataset == 'capitolattack':
    data_dir = '../data/capitolattack'
    file1 = os.path.join(data_dir,'cnn.csv')
    file2 = os.path.join(data_dir,'foxnews.csv')
  elif dataset == 'nine1':
    data_dir = '../data/nine1'
    file1 = os.path.join(data_dir,'ettday.json')
    file2 = os.path.join(data_dir,'tvbs.json')

  def getKeyData(file, news_source):
    data = read_csv(file)
    header = [s.lower() for s in data[0]]
    output = []
    for i in range(1, len(data)):
      row = data[i]
      values = []
      for key in keys:
        if key == 'source':
          row[header.index(key)] = news_source
        values.append(row[header.index(key)])
      output.append(values)
    return output

  def getKeyDataCN(file, news_source):
    data = read_json(file)
    new_data = []
    # keys = ['date', 'source', 'headline', 'content', 'url']
    # text url date title
    for i in range(len(data)):
      item = []
      item.append(data[i]['date'])
      item.append(news_source)
      item.append(fanti2simple(data[i].title))
      item.append(fanti2simple(data[i].text))
      item.append(data[i].url)
      new_data.append(item)
    return new_data

  def cleanData(data):
    url_index = keys.index('url')
    source_index = keys.index('source')
    content_index = keys.index('content')
    headline_index = keys.index('headline')
    clean_data = []
    mark = {}
    mark_title = {}
    # 除掉相似文章
    for d in data:
      if d[content_index].strip() == '':
        continue
      if d[headline_index].strip() == '':
        continue
      hid = ''.join(re.sub('['+string.punctuation+']', '', d[headline_index]).split(' '))
      if hid in mark_title:
        continue
      mark_title[hid] = True
      if 'transcripts.cnn.com' in d[url_index]:
        continue
      url = d[url_index].split('/')
      url = ''.join(url)
      # print(url)
      if url in mark:
        continue
      mark[url] = True
      clean_data.append(d)

    return clean_data

  keys = ['date', 'source', 'headline', 'content', 'url']
  if dataset == 'nine1':
    news1 = cleanData(getKeyDataCN(file1, 'ettoday'))
    news2 = cleanData(getKeyDataCN(file2, 'tvbs'))
  else:
    news1 = cleanData(getKeyData(file1, 'cnn'))
    news2 = cleanData(getKeyData(file2, 'foxnews'))
  news = news1 + news2
  id_news = []
  def getHash(text):
    return hashlib.sha256(bytes(text, encoding = "utf8")).hexdigest()
  for i in range(len(news)):
    id_news.append([getHash(news[i][1] + news[i][2])] + news[i])
  output = {'news': id_news, 'keys': ['id'] + keys}
  path = '../data/' + dataset + '/1_merge_data.json'

  write_json(output, path)
  print(len(news))

def getContentVector(dataset):
  model = SentenceTransformer('all-MiniLM-L6-v2')
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news = indata['news']
  keys = indata['keys']
  content_index = keys.index('content')
  id_index = keys.index('id')
  id2vector = {}

  for i in range(len(news)):
    print('index', i)
    text = news[i][content_index]
    id = news[i][id_index]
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

    if len(vectors) == 0:
      print(id, text)
    id2vector[id] = (t_v / len(vectors)).tolist()
  write_json(id2vector, '../data/' + dataset + '/2_id2content_vector.json')

def addEntity(dataset):
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news = indata['news']
  keys = indata['keys']
  content_index = keys.index('content')
  id_index = keys.index('id')
  id2entities = {}
  for i in range(len(news)):
    text = news[i][content_index]
    id = news[i][id_index]
    entities = entity_recognition(text)
    id2entities[id] = entities

  write_json(id2entities, '../data/' + dataset + '/3_id2entities.json')


def summarizeEntities(dataset):
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news = indata['news']
  id2source = {}
  for article in news:
    id2source[article[0]] = article[2]


  id2entities = read_json(path = '../data/' + dataset + '/3_id2entities.json')
  source_type_entities = {'cnn': {}, 'foxnews': {}}
  for id in id2entities:
    s = id2source[id]
    o_entities = id2entities[id]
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
        for e in entities[0: 100]:
            output[type].append([e[0], e[1]])

    return output

  source1_entities = getTop(source_type_entities['cnn'])
  source2_entities = getTop(source_type_entities['foxnews'])

  output = {'cnn': source1_entities, 'foxnews': source2_entities}

  write_json(output, '../data/' + dataset + '/4_entities_info.json')

# def summarizeTimeInformation(dataset):
#   indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
#   news = indata['news']
#   id2vector = read_json('../data/' + dataset + '/2_id2content_vector.json')
#   # keys = ['id', date', 'source', 'headline', 'content', 'url']
#   data = [[a[2], a[1], id2vector[a[0]]] for a in news]
  
#   min_day = datetime.datetime.strptime("2030-10-01", "%Y-%m-%d")
#   max_day = datetime.datetime.strptime("2000-10-01", "%Y-%m-%d")

#   for item in data:
#     item[1] = date_conversion(item[1])
#     max_day = max(max_day, item[1])
#     min_day = min(min_day, item[1])

#   delta_days = (max_day - min_day).days
#   print('first day', min_day.strftime("%Y-%m-%d"))
#   print('last day', max_day.strftime("%Y-%m-%d"))

#   print('delta_days', delta_days)

#   # return
#   vector_len = len(data[0][2])

#   time_slots_articles = [[] for i in range(0, delta_days + 1)]
#   start_day = min_day
#   for item in data:
#     d = (item[1] - start_day).days
#     time_slots_articles[d].append(item)

#   time_slots_info = []

#   source1_name = 'cnn'
#   index = 0
#   for articles in time_slots_articles:
#     source1_num = 0
#     source2_num = 0
#     source1_vector = [ 0 for i in range(vector_len) ]
#     source2_vector = [ 0 for i in range(vector_len) ]
#     # index = index + 1
#     # if index > 0:
#     #   break
#     for a in articles:
#       if a[0] == source1_name:
#         source1_num += 1
#         source1_vector = add_vector(source1_vector, a[2])
#       else:
#         source2_num += 1
#         source2_vector = add_vector(source2_vector, a[2])

#     source1_vector = vector_divide_num(source1_vector, source1_num)
#     source2_vector = vector_divide_num(source2_vector, source2_num)
#     dis = cal_vector_dis(source1_vector, source2_vector)

#     time_slots_info.append({'source1_num': source1_num, 'source2_num': source2_num})

#     # time_slots_info.append({'source1_num': source1_num, 'source2_num': source2_num, 'source1_vector': source1_vector, 'source2_vector': source2_vector})

#     # print(source1_num, source2_num)
#     # 
#   time_info = {'start_date': min_day.strftime("%Y-%m-%d"), 'time_slots': time_slots_info}

#   output_folder = "../data/" + dataset
#   write_json(time_info, output_folder + '/5_time_info.json')

def getId2Words(dataset):
  s1 = read_json('./stopwords/stopwords.json')
  s2 = read_file('./stopwords/' + dataset + '_stopwords')
  stopwords = set(s1 + s2)
  id2words = {}
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news_array = indata['news']
  # keys = ['id', date', 'source', 'headline', 'content', 'url']
  for news in news_array:
    news[4] = remove_entity(news[4])
    # all_words = re.sub('['+string.punctuation+']', '', news[3]).split()
    all_words = get_origianl_words(news[4])
    clean_words = []
    for word in all_words:
      if len(word) < 3:
        continue
      if word in stopwords:
        continue
      clean_words.append(word)
    id2words[news[0]] = clean_words

  output_folder = "../data/" + dataset
  write_json(id2words, output_folder + '/6_id2words.json')

def addWords2Entities(dataset):

  entities_info = read_json('../data/' + dataset + '/4_entities_info.json')
  id2words = read_json('../data/' + dataset + '/6_id2words.json')

  stopwords = set(read_file('./stopwords/' + dataset + '_stopwords'))

  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news_array = indata['news']
  id2source = {}
  # keys = ['id', date', 'source', 'headline', 'content', 'url']
  source1 = 'cnn'
  source2 = 'foxnews'


  for news in news_array:
    id2source[news[0]] = news[2]
  words_info = {}
  for id in id2words:
    words = list(set(id2words[id])) # 去掉重复词
    source = id2source[id]

    for word in words:
      if word in stopwords:
        continue
      if not word in words_info:
        words_info[word] = [0, 0]
      if source == source1:
        words_info[word][0] += 1
      else:
        words_info[word][1] += 1

  words = words_fre_cal(words_info)[0: 200]
  entities_info[source1]['KEYWORDS'] = []
  entities_info[source2]['KEYWORDS'] = []

  for word in words:
    w = word[0]
    a = word[1]
    b = word[2]
    entities_info[source1]['KEYWORDS'].append([w, a])
    entities_info[source2]['KEYWORDS'].append([w, b])

  write_json(entities_info, "../data/" + dataset + "/4_entities_info_plus_keywords.json")


def splitArticles(dataset):
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news_array = indata['news']
  id2paragraphs_info = {}
  # keys = ['id', date', 'source', 'headline', 'content', 'url']
  for news in news_array:
    id2paragraphs_info[news[0]] = splitTextSegementsSentence(news[4])
  write_json(id2paragraphs_info, "../data/" + dataset + "/7_id2article_segements.json")

def getTopics(dataset, topic_num, lamda):
  id2words = read_json('../data/' + dataset + '/6_id2words.json')
  LDA_topics(id2words, topic_num,lamda, dataset)



def addDistanceMatrix(dataset, w, w1, w2, topic_num, lamda):
  # w, 标题和内容相似度分配, w 是内容占比
  # w1 文本占比，
  # w2 实体占比
  # 1 - w1, w2 时间占比
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')
  news_array = indata['news']
  id2vector = read_json('../data/' + dataset + '/2_id2content_vector.json')
  id2entities = read_json(path = '../data/' + dataset + '/3_id2entities.json')
  table_columns = ['id', 'date', 'entities', 'content_vector', 'headline_vector']
  id2topic_vector = get_documents_topics('../data/' + dataset + '/topic/' + 'topic_num' + str(topic_num) + '_lamda' + str(lamda) + '.json')

  # keys = ['id', date', 'source', 'headline', 'content', 'url']
  # data = getDataFromTableByColumns(cur, read_table_name, table_columns, -1)
  # table_columns = ['id', 'date', 'entities', 'content_vector', 'headline_vector'] 
  data = []
  vector_len = len(list(id2vector.values())[0])
  for news in news_array:
    data.append([news[0], news[1], id2entities[news[0]], id2vector[news[0]], np.zeros((1, vector_len))])
    # 不使用headline 向量
  matrix = cal_distance_matrix(data, table_columns, id2topic_vector, w, w1, w2)
  matrix_index2news_id = {}
  for i in range(len(data)):
    matrix_index2news_id[i] = data[i][0]

  info_id = dataset + '_distance_matrix_cnn_foxnews_w_' + str(w) + '_w1_' + str(w1) + '_w2_' + str(w2)
  info = json.dumps({'matrix': matrix, 'matrix_index2news_id': matrix_index2news_id})

  print('calculation done')

  output_folder = "../data/" + dataset + '/matrix/'

  if not os.path.exists(output_folder):
    os.mkdir(output_folder)

  write_json({'matrix': matrix, 'matrix_index2news_id': matrix_index2news_id}, output_folder + 'matrix_' + str(w) + '_' + str(w1) + '_' + str(w2) + '.json')






def addHierarchicalClustering(dataset, w, w1, w2):
  
  source1 = 'cnn'
  source2 = 'foxnews'
  
  matrix_path = "../data/" + dataset + '/matrix/' + 'matrix_' + str(w) + '_' + str(w1) + '_' + str(w2) + '.json'
  matrix_info = read_json(matrix_path)
  matrix = matrix_info['matrix']
  matrix_index2news_id = matrix_info['matrix_index2news_id']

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


  def goTree(node):
    for i in range(len(node['articles'])):
      node['articles'][i] = matrix_index2news_id[str(node['articles'][i])]
    if 'children' in node:
      for child in node['children']:
        goTree(child)
    # else:
    #   entity_info = {}
    #   for i in range(len(node['articles'])):
    #     _source = id2info[node['articles'][i]]['source']
    #     entities = id2info[node['articles'][i]]['entities']
    #     for e in entities:
    #       if not e[0] in entity_info:
    #         entity_info[e[0]] = [0, 0]
    #       if _source == source1:
    #         entity_info[e[0]][0] += 1
    #       else:
    #         entity_info[e[0]][1] += 1
    #   node['entities'] = entity_info

  goTree(tree)

  # setLeafToNode(tree)

  # setLeafAncestors(tree, parent, tree['id'])

  # setEntitiesToNode(tree)

  write_json({'tree': tree}, output_folder + '/clustering_min_node_size_' + str(const_min) + '_cnum_'+ str(r_c_num) + '_' + str(c_num) +'.json')



event = 'debate'
# mergeData(event)
# getContentVector(event)

# addEntity(event)
# summarizeEntities(event)
# getId2Words(event)
# addWords2Entities(event)

topic_num = 9
lamda = 0.6
getTopics(event, topic_num, lamda)
w = 1 # 标题和内容分配比例，w 是内容占比
w1 = 0.8 # w1, 文本相似度比例
w2 = 0 # 实体相似比, 1 - w1 - w2 时间接近占比
# addDistanceMatrix(event, w, w1, w2, topic_num, lamda)

# addHierarchicalClustering(event, w, w1, w2)
