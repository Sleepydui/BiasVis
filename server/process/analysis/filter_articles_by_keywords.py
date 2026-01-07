# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-07-06 14:40:16
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-07-06 15:11:15
import json
from util import getDataFromTableByColumns, write_csv, read_file, read_csv
from metric import cal_distance_matrix
import os
import nltk
import re
from nltk.stem.snowball import SnowballStemmer
stemmer = SnowballStemmer("english")


def getKeywords(dataset):
  return read_file('./' + dataset + '/keywords/keywords')


def getArticles(dataset):
  path = "./" + dataset + '/articles/all_data.csv'

  data = read_csv(path)

  return data[:1], data[0]

def tokenize_only(text):
    tokens = [word.lower() for word in nltk.word_tokenize(text)]
    return tokens

def calcSource(articles, columns):
  source_index = columns.index('source')
  cnn_num = 0
  foxnews_num = 0
  for d in articles:
    if d[source_index] == 'cnn':
      cnn_num += 1
    else:
      foxnews_num += 1

  return cnn_num, foxnews_num

def filterArticles(dataset, articles, columns, keywords):
  good_articles = []
  good_columns = columns + ['keywords']
  bad_articles = []
  content_index = columns.index('content')
  
  keywords = set(keywords)
  for d in articles:
    nd = d
    words = tokenize_only(d[content_index])
    in_words = []
    for word in words:
      if word in keywords:
        in_words.append(word)

    if len(in_words) > 0:
      nd.append(",".join(in_words))
      good_articles.append(nd)
    else:
      bad_articles.append(nd)

  print('good articles:')
  print(calcSource(good_articles, good_columns))
  print('bad articles:')
  print(calcSource(bad_articles, columns))
  good_path = "./" + dataset + '/articles/good_data.csv'
  write_csv([good_columns] + good_articles, good_path)
  bad_path = "./" + dataset + '/articles/bad_data.csv'
  write_csv([columns] + bad_articles, bad_path)



dataset = 'debate'

keywords = getKeywords(dataset)

articles, columns = getArticles(dataset)

filterArticles(dataset, articles, columns, keywords)