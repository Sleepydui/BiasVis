# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2021-12-20 21:19:00
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-02-24 23:15:07


import jieba
import jieba.posseg as pseg
import re
import json
import csv
import opencc

converter = opencc.OpenCC('t2s.json')
converter2 = opencc.OpenCC('s2t.json')

jieba.load_userdict('./user_dict.txt')


source = 'setn'
jieba.enable_paddle()


articles = []

with open('../../data/taiwan/' + source + '.csv', 'r') as f:
  news_list = list(csv.reader(f))
  news_header = news_list[0]
  news_list = news_list[1:]

  print(news_header)

  for article in news_list:
    article_dict = {}

    for i in range(len(news_header)):
      article_dict[news_header[i]] = article[i]
    
    article_dict['words'] = []
    text = article_dict['text']
    source = article_dict['source']
    if source == 'setn' or source == 'ebc':
      paragraphs = text.split('\n\n') # remove the reporter name
      text = '\n\n'.join(paragraphs[1:])

    words = pseg.cut(converter.convert(text), use_paddle=True)
    for word, flag in words:
      word = re.sub('\W*', '', word)
      if word == '':
        continue
      # print(word, flag)
      article_dict['words'].append([converter2.convert(word), flag])

    articles.append(article_dict)


with open('../../entity_data/taiwan/' + source + '.json', 'w', encoding='utf-8') as f:
  json.dump(articles, f, ensure_ascii=False)






      