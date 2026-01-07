# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2023-02-11 22:42:21
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-04-03 21:19:29
# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2023-02-07 11:35:57
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-02-11 16:02:29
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

from util import read_json, write_json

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



def LDA_topics(id2words, topic_num, lamda, dataset):
  news_ids = list(id2words.keys())
  documents_keywords = list(id2words.values())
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

  printed_topics_keywords = []
  for topic in lda.print_topics(num_words = 30):
      # termNumber = topic[0]
      # print(topic[0], ':', sep='')
      listOfTerms = topic[1].split('+')
      array = []
      for term in listOfTerms:
          listItems = term.split('*')
          # print(listItems[1], ':', listItems[0])
          array.append([listItems[1].strip(' ').strip('"'), listItems[0].strip()])
      printed_topics_keywords.append(array)
          
  # print(topics_keywords)
  # print(lda.get_document_topics(corpus[0]))
  # 
  # 
  print('get topic words')

  topics_keywords = getRelevantTopics(lda, corpus, dictionary, topic_num, lamda)

  for i in range(len(corpus)):
    array = [[a[0], str(a[1])] for a in lda.get_document_topics(corpus[i]) ]
    # print(array)
    documents_topics.append({'id': news_ids[i], 'topics': array})
  
  info = {'documents_topics': documents_topics, 'topics_keywords': topics_keywords, 'printed_topics': printed_topics_keywords}

  if not os.path.exists("../data/" + dataset + "/topic/"):
    os.mkdir("../data/" + dataset + "/topic/")

  path = "../data/" + dataset + "/topic/topic_num" + str(topic_num) + '_lamda' + str(lamda)

  visual(lda, corpus, dictionary, path)

  write_json(info, path + '.json')

def visual(lda, corpus, dictionary, path):
  vis = gensimvis.prepare(lda, corpus, dictionary, sort_topics = False)
  pyLDAvis.save_html(vis, path + '.html')

# b9ea04fac96d3c9e32410186daf03f9e131f2dc994584942d51ed3d761a81071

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


  topic_data = gensimvis.prepare(lda, corpus, dictionary, sort_topics = False) 
  # 默认，输出顺序 对于 sort topics by topic proportion
  # 输出的顺序，和lda.get_document_topics 不一致，要改成 False
  all_topics = [] 
  num_terms = 30 # Adjust number of words to represent each topic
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

  dataset = 'debate'



  path = 'lda_vis/documents_words/' + dataset + '.json'

  if not os.path.exists(path):
    news_array = read_json("../data/" + dataset + "/news_info.json")['news_array']
    documents_words = getDocumentsWords(news_array)
    write_json(documents_words, path)

  documents_words = read_json(path)



  print('topics')

  topic_num = 10

  LDA_topics(documents_words, topic_num, dataset)

