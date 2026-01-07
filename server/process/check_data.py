# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2023-02-07 11:35:57
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-03-02 21:57:10
# 
# 
# 
# 

import jieba as jb
import numpy as np
from gensim import corpora
from gensim.models import LdaModel
from gensim.corpora import Dictionary
from gensim.models import CoherenceModel
import re
import json
import os
# import opencc
import pyLDAvis
import pyLDAvis.gensim_models as gensimvis

from keywords import * 

from util import *

def getDocumentsWords(news_array):
  s1 = read_json('./stopwords/stopwords.json')
  s2 = read_file('./stopwords/debate_stopwords')
  stopwords = set(s1 + s2)
  all_news_words = []
  for news in news_array:
    news[3] = remove_entity(news[3])
    # all_words = re.sub('['+string.punctuation+']', '', news[3]).split()
    all_words = get_origianl_words(news[3])
    clean_words = []
    for word in all_words:
      if len(word) < 3:
        continue
      if word in stopwords:
        continue
      clean_words.append(word)
    all_news_words.append({'id': news[0] ,'words': clean_words})

  return all_news_words



def LDA_topics(documents_ids_keywords, topic_num, dataset):
  news_ids = [d['id'] for d in documents_ids_keywords]
  documents_keywords = [d['words'] for d in documents_ids_keywords]
  dictionary = corpora.Dictionary(documents_keywords)
  corpus = [dictionary.doc2bow(document) for document in documents_keywords]
  lda = LdaModel(corpus = corpus, id2word = dictionary, num_topics= topic_num, passes = 20) 
  # passes 训练次数

  per = 0
  coh = 0
  # Compute Perplexity
  # per = lda.log_perplexity(corpus)
  # print('Perplexity: ', per)  
  # # a measure of how good the model is. lower the better.

  # # Compute Coherence Score
  # coherence_model_lda = CoherenceModel(model=lda, texts = documents_keywords, dictionary = dictionary, coherence='c_v')
  # coh = coherence_model_lda.get_coherence()
  # print('Coherence Score: ', coh)
  # Higher the topic coherence, the topic is more human interpretable.

  # return {}

  documents_topics = []

  topics_keywords = []
  for topic in lda.print_topics(num_words = 30):
      # termNumber = topic[0]
      # print(topic[0], ':', sep='')
      listOfTerms = topic[1].split('+')
      array = []
      for term in listOfTerms:
          listItems = term.split('*')
          # print(listItems[1], ':', listItems[0])
          array.append([listItems[1].strip(' ').strip('"'), listItems[0].strip()])
      topics_keywords.append(array)
          
  # print(topics_keywords)
  # print(lda.get_document_topics(corpus[0]))
  # 
  # 
  print('get topic words')

  topics_keywords = getRelevantTopics(lda, corpus, dictionary, topic_num, 0.6)

  for i in range(len(corpus)):
    array = [[a[0], str(a[1])] for a in lda.get_document_topics(corpus[i]) ]
    # print(array)
    documents_topics.append({'id': news_ids[i], 'topics': array})
  # print(documents_topics)
  
  info = {'documents_topics': documents_topics, 'topics_keywords': topics_keywords}

  # pre = 'per_' + str(round(per * 100) / 100) + '_coh_' + str(round(coh * 100) / 100)
  # pre = ''
  pre = dataset + '_topic_' + str(topic_num)

  path = 'lda_vis/documents_topics/' + pre

  visual(lda, corpus, dictionary, pre)

  write_json(info, path + '.json')

def visual(lda, corpus, dictionary, path):
  vis = gensimvis.prepare(lda, corpus, dictionary)
  pyLDAvis.save_html(vis, './lda_vis/' + path + '.html')


def getRelevantTopics(lda, corpus, dictionary, num_topics, lambd):

  # def custom_relevance_metric(term_weights, topic, topic_idx):
  #     return term_weights[topic_idx, topic]

  # for topic_idx, topic in lda.show_topics(num_topics = num_topics, formatted=False):
  #     print(topic_idx)
  #     print(topic)
  #     topic_keywords = sorted(topic, key=lambda x: custom_relevance_metric(lda.state.get_lambda(), x[0], topic_idx), reverse=True)
  #     topic_keywords = [(word, round(weight, 3)) for word, weight in topic_keywords]
  #     print(f"Topic #{topic_idx}:")
  #     print(topic_keywords)


  topic_data = gensimvis.prepare(lda, corpus, dictionary)
  all_topics = []
  num_terms = 20 # Adjust number of words to represent each topic
  lambd = 0.6 # Adjust this accordingly based on tuning above
  for i in range(1, num_topics + 1): #Adjust this to reflect number of topics chosen for final LDA model
      topic = topic_data.topic_info[topic_data.topic_info.Category == 'Topic'+ str(i)].copy()
      topic['relevance'] = topic['loglift']*(1-lambd) + topic['logprob'] * lambd
      topic_words = topic.sort_values(by='relevance', ascending=False).Term[:num_terms].values

      # print(type(topic_words))
      topic_words = topic_words.tolist()
      # print(topic_words)
      all_topics.append(topic_words)

  return all_topics

if __name__ == "__main__":

  # dataset = 'debate'
  # indata = read_json(path = '../data/' + dataset + '/matrix/matrix_1_0.8_0.json')
  # news = indata['matrix_index2news_id']
  # print(news)
  # 
  dataset = 'nine1'
  indata = read_json(path = '../data/' + dataset + '/1_merge_data.json')['news']
  # 2022-12-29 18:48:00+08:00
  t_max1 = date_conversion('2018-11-11 00:00:00')
  t_min1 = date_conversion('2024-11-11 00:00:00')
  source1 = 'ettoday'
  for item in indata:
    if item[2] == source1:
      t_max1 = max(t_max1, date_conversion(item[1]))
      t_min1 = min(t_min1, date_conversion(item[1]))

  print(t_min1, t_max1)


  t_max1 = date_conversion('2018-11-11 00:00:00')
  t_min1 = date_conversion('2024-11-11 00:00:00')
  source1 = 'tvbs'
  for item in indata:
    if item[2] == source1:
      t_max1 = max(t_max1, date_conversion(item[1]))
      t_min1 = min(t_min1, date_conversion(item[1]))

  print(t_min1, t_max1)



  # print(news[1][4])
  # path = 'lda_vis/documents_words/' + dataset + '.json'

  # if not os.path.exists(path):
  #   news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
  #   documents_words = getDocumentsWords(news_array)
  #   write_json(documents_words, path)

  # documents_words = read_json(path)



  # print('topics')

  # topic_num = 10

  # LDA_topics(documents_words, topic_num, dataset)

  # write_json(documents_topics, path2)















# def summarizeKeywords(dataset, source1):
#   input_folder = "../data/" + dataset
#   news_array = read_json(input_folder + '/' + "news_info.json")['news_array']
#   title_keywords = []
#   stopwords = set(read_json('./stopwords/stopwords.json'))
#   stopwords2 = set(read_file('./stopwords/'+ dataset + '_stopwords'))
#   content_keywords = []
#   # ['id', 'source', 'headline' ,'content', 'content_vector', 'entities', 'date'] 
#   words_fre = {}
#   for news in news_array:
#     title_keywords = title_keywords + split_words_from_text(news[2], stopwords, stopwords2)
#     # 每篇文章的词，出现只统计一次
#     words = split_words_from_text(news[3], stopwords, stopwords2)
#     index = 1
#     if news[1] != source1:
#       index = 2


#     o_entities = json.loads(news[5])
#     entities = []
#     entities_words = []

#     for e in o_entities:
#       if e[1] == 'PERSON' or e[1] == 'GPE':
#         entities.append(e[0])
#         entities_words = entities_words + e[0].split(' ')


#     for w in words:
#       # 避免，关键词和实体重复计算
#       if w in entities_words:
#         continue
#       if not w in words_fre:
#         words_fre[w] = [w, 0 , 0]
#       words_fre[w][index] += 1
#     # 太多识别不对的地方，有的地方，会把trump不认为是人。。。
#     for e in set(entities):
#       # e = refineEntity(e)
#       if not e in words_fre:
#         words_fre[e] = [e, 0, 0]
#       words_fre[e][index] += 1

#     content_keywords = content_keywords + words




#   top_title_keywords = aggregate_keywords(title_keywords)
#   top_content_keywords = aggregate_keywords(content_keywords)

#   output_folder = "../data/" + dataset + "/"
#   if not os.path.exists(output_folder):
#     os.mkdir(output_folder)

#   if not os.path.exists(output_folder + 'words'):
#     os.mkdir(output_folder + 'words')
#   write_json(top_title_keywords, output_folder + '/words/title_keywords.json')
#   write_json(top_content_keywords, output_folder + '/words/content_keywords.json')
#   write_json(words_fre, output_folder + '/words/words_fre.json')

#   csv_array = [['source', 'date', 'headline', 'content']]

#   for news in news_array:
#     csv_array.append([news[1], news[6], news[2], news[3]])

#   if not os.path.exists(output_folder + 'news_clean'):
#     os.mkdir(output_folder + 'news_clean')


#   write_csv(csv_array, output_folder + '/news_clean/all.csv')