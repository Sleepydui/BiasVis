# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-02-21 21:23:47
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-02-26 23:14:29

import json
import topic_modeling
import test

# print(test.a())

def get_content(filename):
  with open('../../entity_data/taiwan/' + filename + '.json', 'r', encoding = 'utf-8') as f:
    articles = json.load(f)
    return articles


def get_entity(filename):
  file = open('./entity/' + filename, 'r')
  entities = []
  lines = file.readlines()
  for line in lines:
    line = line.strip()
    if line != '':
      entities.append(line)

  file.close()
  return entities

compared_data = {}

source1 = 'setn'

compared_data['source1'] = source1
compared_data['data1'] = get_content(source1)


source2 = 'tvbs'

compared_data['source2'] = source2
compared_data['data2'] = get_content(source2)


keywords = get_entity('keywords')
location = get_entity('location')
person = get_entity('person')

# print(keywords, location, person)

compared_data['keywords'] = keywords
compared_data['location'] = location
compared_data['person'] = person


documents = []
index = 0
for article in compared_data['data1']:
  article['index'] = index
  # documents.append(article['text'])
  documents.append(article['title'])
  index += 1

for article in compared_data['data2']:
  article['index'] = index
  # documents.append(article['text'])
  documents.append(article['title'])
  index += 1

topics = topic_modeling.get_topics(documents)

compared_data['topics'] = topics



with open('../../../client/static/' + source1 + '_' + source2 + '.json', 'w', encoding='utf-8') as f:
  json.dump(compared_data, f, ensure_ascii=False)





