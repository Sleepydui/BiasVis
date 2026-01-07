from functools import partial
import json
import csv
from logging import root
import sys
import os
import numpy as np
import datetime 
import math

from sklearn.manifold import TSNE
from util import read_json, with_weight, date_conversion, write_json
from metrics import preprocess, article_similarity, content_similarity
from algorithm import hierarchical_clustering
from sentence_transformers import SentenceTransformer

# data format
#  [
#   {
#     'source': 'A',
#     'articles': [
#       'content': '',
#       'pos': [],
#       'published':'',
#       'source':'',
#       'title':''
#       'url':''
#      ]
#   },
#   {
#     'source': 'B'
#      ...
#   }
#  ]

# def dist(a, b):
#     return math.sqrt((a[0]-b[0])**2+(a[1]-b[1])**2)


def dist(a,b):
    a = np.array(a).astype(float)
    b = np.array(b).astype(float)
    dist = np.sqrt(np.sum(np.square(a - b)))
    return dist

def tsne(vectors, metric='euclidean'):
  X = np.array(vectors).astype(float)
  X_embedded = TSNE(n_components=2, metric=metric).fit_transform(X)

  return X_embedded


def debate_data_statistics():
    dataset = 'capitol'
    if dataset == 'debate':
        data_dir = './data/debates'
        cnn_file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
        foxnews_file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        cnn_file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')
        foxnews_file = os.path.join(data_dir,'2021 United States Capitol attack-FOX.json')

    _cnn = read_json(cnn_file)['articles']
    cnn = []
    for a in _cnn:
        url = a[2]
        if 'transcripts.cnn.com' not in url:
            cnn.append(a)    
    foxnews = read_json(foxnews_file)['articles']

    # summarize url
    urls = {}
    for a in cnn:
        url = a[2]
        url = url.split('/')[2]
        if url in urls:
            urls[url] += 1
        else:
            urls[url] = 1
    print(urls)

    # # summarize transcripts.cnn.com title
    # max_l = 0
    # min_l = 1e6
    # cnt = 0
    # total_l = 0
    # for a in cnn:   
    #     url = a[2]
    #     if 'transcripts.cnn.com' in url:
    #         cnt += 1
    #         title = a[1]
    #         l = len(title.split(';'))
    #         if l > max_l:
    #             max_l = l
    #         elif l < min_l:
    #             min_l = l
    #         total_l += l

    # print('cnt', cnt)
    # print('max length', max_l)
    # print('min length', min_l)    
    # print('average length', total_l/cnt)

    # # check transcripts.cnn.com title
    # for a in cnn:
    #     url = a[2]
    #     if 'transcripts.cnn.com' in url:
    #         title = a[1]
    #         l = len(title.split(';'))
    #         if l == 17:
    #             print(url)
    #             print(title)
    #             print('------------------------')

    # summarize tag in link, such as politics, opinions
    tags = {}
    for a in cnn:
        url = a[2]
        # print(url)
        tag = url.split('/')[6]    # 6 for cnn, 3 for foxnews
        if tag in tags:
            tags[tag] += 1
        else:
            tags[tag] = 1
    tags = sorted(tags.items(), key=lambda x:x[1], reverse=True)
    print(tags)

    # summarize article length
    max_l = 0
    min_l = 1e6
    cnt = 0
    total_l = 0
    short = 0
    for a in cnn:   
        cnt += 1
        content = a[3]
        url = a[2]
        if "/videos/" in url:
            short += 1
            print(url)
        # if "Read More" in content:
        #     short += 1 
        else:
            l = len(content.split())
            if l < 300 and l > 100:
                print(a[2])
                print(content)

            if l > max_l:
                max_l = l
            elif l < min_l:
                min_l = l
            total_l += l
    print('cnt', cnt)
    print('max length', max_l)
    print('min length', min_l)    
    print('average length', total_l/(cnt-short))
    print('short', short)

def get_date_range(dates):
    min_date = max_date = dates[0]
    for date in dates:
        if date < min_date:
            min_date = date
        elif date > max_date:
            max_date = date

    return abs((max_date-min_date).days)+1

def convert_dis_matrix_to_sim_matrix(dis_matrix):
    l = len(dis_matrix[0])
    sim_matrix = np.ones((l,l))
    for i in range(l):
        for j in range(l):
            if j < i:
                sim_matrix[i][j] = sim_matrix[j][i] = 1 - dis_matrix[i][j]
    return sim_matrix.tolist()

def get_second_layer(i, parent, root):
    while parent[i] != root:
        i = parent[i]

    return i

def get_two_articles(a, b, article_ids, dataset):
    if dataset == 'debate':
        data_dir = './data/debates'
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
    
    file = os.path.join(data_dir, dataset + '_' + str(article_ids[0]) + '_' + str(article_ids[1]) + '.json')
    if os.path.exists(file):
        matrix = read_json(file)
    else:
        model = SentenceTransformer('all-MiniLM-L6-v2')
        la = len(a)
        lb = len(b)
        matrix = [[0 for j in range(lb)] for i in range(la)]

        for i in range(la):
            emb1 = model.encode(a[i])
            for j in range(lb):
                emb2 = model.encode(b[j])
                matrix[i][j] = content_similarity(emb1, emb2)
        write_json(matrix, file)

    return matrix                


def get_entity_data(dataset):
    if dataset == 'debate':
        data_dir = './data/debates/entities'
        cnn_file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
        foxnews_file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack/entities'
        cnn_file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')
        foxnews_file = os.path.join(data_dir,'2021 United States Capitol attack-FOX.json')

    cnn = read_json(cnn_file)
    foxnews = read_json(foxnews_file)

    return [{'source': 'cnn', 'entities': cnn}, {'source': 'foxnews', 'entities': foxnews}]

def get_data(w, w1, w2, dataset):
    if dataset == 'debate':
        data_dir = './data/debates'
        cnn_file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
        foxnews_file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        cnn_file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')
        foxnews_file = os.path.join(data_dir,'2021 United States Capitol attack-FOX.json')

    _cnn = read_json(cnn_file)['articles']
    print('original cnn articles:', len(_cnn))
    cnn = []
    mark = {}
    for a in _cnn:
        url = a[2]
        url = url.split('/')
        # [-2:]
        url = ''.join(url)
        if url not in mark:
            mark[url] = 1
            cnn.append(a)

    foxnews = read_json(foxnews_file)['articles']
    # cnn = cnn[:200]
    # foxnews = foxnews[:200]
    cnn_num = len(cnn)
    foxnews_num = len(foxnews)

    print('cnn articles:',cnn_num)
    print('foxnews articles:',foxnews_num)


    layers = 3
    # projection by distance matrix
    proj_file = os.path.join(data_dir, 'projection_cnn_foxnews_w_' + str(w) + '_w1_' + str(w1) + '_w2_' + str(w2) + '.json')
    dis_file = os.path.join(data_dir, 'distance_matrix_cnn_foxnews_w_' + str(w) + '_w1_' + str(w1) + '_w2_' + str(w2) + '.json')
    cluster_file = os.path.join(data_dir, 'cluster_cnn_foxnews_w_' + str(w) + '_w1_' + str(w1) + '_w2_' + str(w2) + '_layer_' + str(layers) + '.json')

    if os.path.exists(dis_file):
        dis_matrix = read_json(dis_file)
    else:
        total = cnn + foxnews
        total = [preprocess(t, w) for t in total]
        l = cnn_num+foxnews_num

        date_range = get_date_range([t['date'] for t in total])
        print('date range', date_range)

        dis_matrix = np.zeros((l,l))
        for i in range(l):
            for j in range(l):
                if j < i:
                    dis = 1 - article_similarity(total[i], total[j], w1,w2,date_range)
                    dis_matrix[i][j] = dis_matrix[j][i] = dis

        write_json(dis_matrix.tolist(), dis_file)

    if os.path.exists(cluster_file):
        hierarchy = read_json(cluster_file)
        root = hierarchy['root']
        parent = hierarchy['parent']
        children = hierarchy['children']
        matrices = hierarchy['matrices']
        matrices.append(convert_dis_matrix_to_sim_matrix(dis_matrix))

    else:
        root, parent, children, matrices = hierarchical_clustering(dis_matrix, layers=layers)
        write_json({'root': root, 'parent': parent, 'children': children, 'matrices': matrices[:2]}, cluster_file)

    print('root', root)
    print(len(children[root]))
    # print(parent)
    # print(children)
    for i in children[root]:
        print('node', i)
        print(len(children[i]))
    
    if os.path.exists(proj_file):
        projection = read_json(proj_file)
    else:
        projection = tsne(dis_matrix, metric='precomputed').tolist()
        write_json(projection, proj_file)

    # projection by title and content vector
    # cnn_vector = [with_weight(a[4], a[5], 0) for a in cnn]
    # foxnews_vector = [with_weight(a[4], a[5], 0) for a in foxnews]

    # vectors = cnn_vector + foxnews_vector 
    # projection = tsne(vectors)

    # print('projection', projection)

    cnn_articles = []
    foxnews_articles = []
    for i, a in enumerate(cnn):
        label = get_second_layer(i, parent, root)
        cnn_articles.append({'source': 'cnn', 'published': a[0], 'title': a[1], 'url': a[2], 'content': a[3], 'pos': projection[i], 'entities':a[6], 'label': label, 'id': i})

    for i, a in enumerate(foxnews):
        label = get_second_layer(cnn_num+i, parent, root)
        foxnews_articles.append({'source': 'foxnews', 'published': a[0], 'title': a[1], 'url': a[2], 'content': a[3], 'pos': projection[cnn_num+i], 'entities':a[6], 'label': label, 'id': cnn_num+i})
    return [{'source': 'cnn', 'articles': cnn_articles}, {'source': 'foxnews', 'articles': foxnews_articles}, {'root': root, 'parent': parent, 'children':children, 'matrices': matrices}]


def test():
    data_dir = './data/debates'
    cnn_file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
    # foxnews_file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')

    _cnn = read_json(cnn_file)['articles']
    cnn = []
    mark = {}
    for a in _cnn:
        url = a[2]
        print(url)
        
        url = url.split('/')[-2:]
        url = ''.join(url)
        print(url)

if __name__ == '__main__':
    get_data(0.3,0.3,0.3, 'capitol')
    # debate_data_statistics()
    # test()