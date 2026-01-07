# from functools import partial
import json
import csv
# from logging import root
import sys
import os
import numpy as np
# import numpy as np
# import datetime 
# import math

# from sklearn.manifold import TSNE
# from util import read_json

# from metrics import get_similarity



def read_json(path):
    data = []
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print('read from', path)
    return data

def write_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    print('write to', path)

# from metrics import preprocess, article_similarity, content_similarity
# from algorithm import hierarchical_clustering
# from sentence_transformers import SentenceTransformer

# conn = pymysql.connect(host='192.168.10.9', db='news_bias', user = 'shuai.chen', password = 'q1w2e3r4')
# 


def get_data(data_name):
  if data_name == 'debate':
    return read_json('./data/debate/clustering_min_node_size_21_cnum_2_2.json')
        # return read_json('./data/debates/clustering_min_node_size_' + str(node_size) + '.json')
  if data_name == 'unrest':
    return read_json('./data/unrest/clustering_min_node_size_14_cnum_2_2.json')
  if data_name == 'nine1':
    return read_json('./data/nine1/clustering_min_node_size_29_cnum_2_2.json')
  if data_name == 'xin_peng':
    return read_json('./data/' + data_name + '/clustering_min_node_size_8_cnum_2_2.json')
  if data_name == 'xin_nan':
    return read_json('./data/' + data_name + '/clustering_min_node_size_13_cnum_2_2.json')
    


def get_words_fre(data_name):
  if data_name == 'debate':
    return read_json('./data/debate/words/words_fre.json')
  if data_name == 'unrest':
    return ''
def get_entity_data(data_name):
  return read_json('./data/' + data_name + '/4_entities_info_plus_keywords.json')

def get_id2entity(data_name):
  return read_json('./data/' + data_name + '/3_id2entities.json')
def get_id2words(data_name):
  return read_json('./data/' + data_name + '/6_id2words.json')



def get_article_info(data_name):
  return read_json('./data/' + data_name + '/7_id2articles.json')

def get_sentences_words(data_name):
  return read_json('./data/' + data_name + '/8_id2sentences_words.json')


def get_topics_info(data_name):
  if data_name == 'debate':
    return read_json('./data/' + data_name + '/topic/topic_num9_lamda0.6.json')
  if data_name == 'unrest':
    return read_json('./data/' + data_name + '/topic/topic_num7_lamda0.6.json')
  if data_name == 'nine1':
    return read_json('./data/' + data_name + '/topic/topic_num8_lamda0.6.json')
  if data_name == 'xin_peng':
    return read_json('./data/' + data_name + '/topic/topic_num8_lamda0.6.json')

  if data_name == 'xin_nan':
    return read_json('./data/' + data_name + '/topic/topic_num9_lamda0.6.json')



def get_article_segments(data_name):
  return read_json('./data/' +  data_name + '/id2article_segements.json')

def get_article_vectors(data_name):
  if data_name == 'debate':
    id2vector = read_json('./data/debate/2_id2content_vector.json')
  
  return id2vector

def get_time_info(data_name):
  return read_json('./data/' + data_name + '/5_time_info.json')


def get_sentence_type_info(data_name):
  return read_json('./data/' + data_name + '/sentence_type.json')



# def get_articles_similarity(article_ids):
#   article_vectors = [id2vector[str(a_id)] for a_id in article_ids]
#   a_len = len(article_ids)
#   similarity_matrix = []
#   for i in range(a_len):
#     similarity_matrix.append([])
#     for j in range(a_len):
#       similarity_matrix[i].append(0)

#   for i in range(a_len):
#     for j in range(i + 1, a_len):
#       # print('---------------------', i, j)
#       similarity_matrix[i][j] = get_similarity(article_vectors[i], article_vectors[j])

#   # print('similarity matrix', similarity_matrix)
#   return similarity_matrix


# def compare_two_articles(article_ids):
#   return {'article_segements': [id2segments[str(article_ids[0])], id2segments[str(article_ids[1])]]}

def get_article_segements(article_ids):
  array = []
  for i in range(len(article_ids)):
    array.append(id2segments[str(article_ids[i])])
  return array


def set_sentence_type(s_id, s_type):
  stdict = read_json('./data/' + data_name + '/5_time_info.json')
  return 



# id2segments = get_article_segments('debate')
# ['id', 'date', 'entities', 'content_vector', 'headline_vector']
id2vector = get_article_vectors('debate')

if __name__ == '__main__':
  # id2segments = get_article_segments('debate')

  # print(id2vector.keys())

  get_articles_similarity(['1', '3', '4'])
  # print(id2segments['2828'])
      