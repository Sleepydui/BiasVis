# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-03-12 23:26:56
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-03-20 16:38:17


import json
import os
import re

import numpy as np

from sklearn.manifold import TSNE

def with_weight(m1, m2, w1):
  return m1 * w1 + m2 * (1 - w1)

def get_vector(vtype):
  file = 'bert_content_vector'
  if vtype == 'title':
    file = 'bert_news_title_vector'

  # filename = '/Users/wakouboy/Projects/VueProjects/Bias/server/data/vastchallenge21/' + file + '.npy'
  filename = './data/vastchallenge21/' + file + '.npy'

  with open(filename, 'rb') as f:
    np_vector = np.load(f)
  # vector = [x.tolist()[0] for x in np_vector]

  # print(len(vector), len(vector[0]))
  return np_vector

def tsne(vectors):
  X = np.array(vectors).astype(float)
  X_embedded = TSNE(n_components=2).fit_transform(X)

  return X_embedded


def get_pair_source(source1, source2, global_articles):

  source1_articles = []
  source2_articles = []

  all_title_vectors = get_vector('title')

  all_content_vectors = get_vector('content')

  all_vectors = with_weight(all_title_vectors, all_content_vectors, 0)

  all_vectors = [x.tolist()[0] for x in all_vectors]


  print(len(all_vectors))
  vectors = []

  id2index = {}

  # with open('/Users/wakouboy/Projects/VueProjects/Bias/server/data/vastchallenge21/news_articles.json', 'r', encoding = 'utf-8') as f:
  with open('./data/vastchallenge21/news_articles.json', 'r', encoding = 'utf-8') as f:

    all_articles = json.load(f)
    for nid in all_articles:
      if all_articles[nid]['source'] == source1:
        all_articles[nid]['id'] = nid
        source1_articles.append(all_articles[nid])
        index = int(nid.split('_')[-1])
        vectors.append(all_vectors[index])
        id2index[nid] = len(vectors) - 1

      if all_articles[nid]['source'] == source2:
        all_articles[nid]['id'] = nid
        source2_articles.append(all_articles[nid])
        index = int(nid.split('_')[-1])
        vectors.append(all_vectors[index])
        id2index[nid] = len(vectors) - 1


    global_articles = source1_articles + source2_articles

    pos = tsne(vectors)

    # print(pos)
    
    for a in source1_articles:
      a['pos'] = str(pos[id2index[a['id']]])
    for a in source2_articles:
      a['pos'] = str(pos[id2index[a['id']]])



  return [{'source': source1, 'articles': source1_articles}, {'source': source2, 'articles': source2_articles}]



# Homeland Illumination
# 
# Kronos Star
# 
# get_vector('content')

# source1 = "Homeland Illumination"

# source2 = "Kronos Star"


# get_pair_source(source1, source2)