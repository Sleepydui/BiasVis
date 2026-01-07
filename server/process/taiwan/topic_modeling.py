# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-02-24 22:04:09
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-02-26 23:16:36
import jieba as jb
import numpy as np
from gensim import corpora
from gensim.models import LdaModel
from gensim.corpora import Dictionary
import re
import json
import opencc
import pyLDAvis
import pyLDAvis.gensim_models as gensimvis
# pyLDAvis.enable_notebook()

jianti2fanti = opencc.OpenCC('s2t.json')
fanti2jianti = opencc.OpenCC('t2s.json')

def stopwordslist(filepath):
    stopwords = [line.strip() for line in open(filepath, 'r', encoding='utf-8').readlines()]
    return stopwords

# 对句子进行分词
def seg_sentence(sentence):
    sentence = re.sub(u'[0-9\.]+', u'', sentence)
    # sentence = fanti2jianti(sentence)
    sentence_seged = jb.cut(sentence.strip())
    stopwords = stopwordslist('./info/stop_words')  # 这里加载停用词的路径
    stopwords = []
    keywords = []
    for word in sentence_seged:
        if word not in stopwords and word.__len__()>1:
            if word != '\t':
              keywords.append(word)
    return keywords

# 主题数量，自动调整
# 手动标记，看一下主题

def LDA_topics(documents_keywords):
  dictionary = corpora.Dictionary(documents_keywords)
  corpus = [dictionary.doc2bow(document) for document in documents_keywords]
  lda = LdaModel(corpus = corpus, id2word = dictionary, num_topics= 5, passes= 50)

  visual(lda, corpus, dictionary)

  return []

  documents_topics = []

  topics_keywords = []
  for topic in lda.print_topics(num_words = 20):
      # termNumber = topic[0]
      # print(topic[0], ':', sep='')
      listOfTerms = topic[1].split('+')
      array = []
      for term in listOfTerms:
          listItems = term.split('*')
          # print(listItems[1], ':', listItems[0])
          array.append([jianti2fanti.convert(listItems[1].strip(' ').strip('"')), listItems[0].strip()])
      topics_keywords.append(array)
          
  # print(topics_keywords)
  # print(lda.get_document_topics(corpus[0]))
  for d in corpus:
    array = [[a[0], a[1]] for a in lda.get_document_topics(d) ]
    documents_topics.append(array)
  # print(documents_topics)
  
  return {'documents_topics': documents_topics, 'topics_keywords': topics_keywords}

def visual(lda, corpus, dictionary):
  vis = gensimvis.prepare(lda, corpus, dictionary)
  pyLDAvis.save_html(vis, 'LDA_Visualization.html')

def get_topics(documents):
  jianti_documents = [ fanti2jianti.convert(d) for d in documents ]
  documents_keywords = [seg_sentence(a) for a in jianti_documents]

  # print(documents_keywords)
  return LDA_topics(documents_keywords)

# 简体字，好像更正确
# a = "這次公投藍營挫敗，投票前被指不表態引來藍營基層怒轟的新北市長侯友宜，稍 早發聲明說尊重公投的結果，呼籲大家團結"
# b = "今晚台灣新聞熱門搜尋話題為「王力宏」。藝人王力宏昨被前妻李靚蕾指控長期劈腿，不僅在各個城市約X、召妓，還與同樣已婚的女星有不正當男女關係，好形象一夕間全毀"
# c = "今晚台灣新聞熱門搜尋話題為「王力宏」。藝人王力宏昨被前妻李靚蕾指控長期劈腿，不僅在各個城市約X、召妓"

# print(get_topics([a, b, c]))