# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-02-23 09:55:21
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-02-23 16:12:21
import json

source = 'tvbs'
with open('../../entity_data/taiwan/' + source + '.json', 'r', encoding='utf-8') as f:
  articles = json.load(f)
  entity_list = []
  entity_dict = {}

  for article in articles:
    for word in article['words']:
      if True or word[1] == 'PER' or word[1] == 'LOC':
        if not word[0] in entity_dict:
          entity_dict[word[0]] = 0
        entity_dict[word[0]] += 1

  for word in entity_dict:
    if len(word) > 1:
      entity_list.append([word, entity_dict[word]])


  entity_list = sorted(entity_list, key=lambda x: x[1], reverse=True) 

  outfile = open(source + '_entity', 'w')

  for i in range(min(len(entity_list), 300)):
    outfile.write(entity_list[i][0] + ' ' + str(entity_list[i][1]) + '\n')


  outfile.close()




