import copy
import math
from sklearn.cluster import KMeans, SpectralClustering, AffinityPropagation,DBSCAN
from sklearn.datasets import make_blobs
from sklearn.metrics import silhouette_score
import numpy as np
import random
import re
import string

from rake_nltk import Rake

from util import read_file, read_json


# from nltk.corpus import stopwords
# en_stops = set(stopwords.words('english'))



root = 0
p = 0
layer_max = 0
matrix = []
affinity_matrix = []
temp_matrix = []
temp_affinity_matrix = []
parent = []
children = []
matrices = []


def dist(a, b):
    return math.sqrt((a[0]-b[0])**2+(a[1]-b[1])**2)

def recursive_clustering(ids, layer):
    global matrix, root, p, affinity_matrix, parent, children, layer_max

    n = len(ids)
    if n <= 2:
        return ids

    if layer > layer_max:
        return ids

    temp_matrix = np.zeros((n,n))
    temp_affinity_matrix = np.ones((n,n))
    max_sim = 0
    min_sim = 1e6
    for i, index1 in enumerate(ids):
        for j, index2 in enumerate(ids):
            if j < i:
                temp_matrix[i][j] = temp_matrix[j][i] = matrix[index1][index2]
                sim = affinity_matrix[index1][index2]
                temp_affinity_matrix[i][j] = temp_affinity_matrix[j][i] = sim
                if sim < min_sim:
                    min_sim = sim
                elif sim > max_sim:
                    max_sim = sim

    print('min_sim', min_sim, 'max_sim', max_sim)

    max_score = 0
    result = []
    cluster_num = -1

    # method 1
    model = AffinityPropagation(affinity='precomputed', random_state=0, preference=min_sim, damping=0.7)
    # model = AffinityPropagation(affinity='precomputed', random_state=0)

    clustering = model.fit(temp_affinity_matrix)
    result = clustering.labels_
    cluster_num = len(set(result))
    print('cluster_num',cluster_num)

    # method 2
    # for k in range(2, min(10, n)):
    #     model = SpectralClustering(n_clusters=k, affinity='precomputed', assign_labels='discretize', random_state=0)
    #     clustering = model.fit(temp_affinity_matrix)
    #     labels = clustering.labels_
    #     score = silhouette_score(temp_matrix, labels=labels, metric='precomputed')
    #     if score > max_score:
    #         max_score = score
    #         result = labels
    #         cluster_num = k
    #     print('layer', layer)
    #     print('score', score)

    # method 3
    # model = DBSCAN(metric='precomputed')
    # clustering = model.fit(temp_matrix)
    # result = clustering.labels_

    # labels = set(result)
    # print(labels)
    # cluster_num = len(labels)
    # print('cluster_num',cluster_num)

    cur_p = p
    p += cluster_num
    for i, l in enumerate(result):
        children[cur_p+l].append(ids[i])

    for i in range(cluster_num):
        nodes = recursive_clustering(copy.deepcopy(children[cur_p+i]), layer+1)    
        children[cur_p+i] = nodes
        for j in nodes:
            parent[j] = cur_p+i

    return list(range(cur_p, cur_p+cluster_num))

def bottom_up(ids, layer):
    global matrix, root, p, affinity_matrix, parent, children, layer_max, temp_affinity_matrix, matrices
    
    n = len(ids)
    if n <= 2:
        return ids

    if layer > layer_max:
        return ids

    max_sim = 0
    min_sim = 1e6
    for i in range(n):
        for j in range(n):
            if j < i:
                sim = matrices[layer_max-layer+1][i][j]
                if sim < min_sim:
                    min_sim = sim
                elif sim > max_sim:
                    max_sim = sim

    print('min_sim', min_sim, 'max_sim', max_sim)

    result = []

    # method 1
    # model = AffinityPropagation(affinity='precomputed', random_state=0, preference=min_sim, damping=0.7)
    model = AffinityPropagation(affinity='precomputed', random_state=0)

    clustering = model.fit(matrices[layer_max-layer+1])
    result = clustering.labels_
    cluster_num = len(set(result))
    print('cluster_num',cluster_num)

    cur_p = p
    p += cluster_num
    for i, l in enumerate(result):
        # 孩子节点暂时保存局部索引
        children[cur_p+l].append(i)
        parent[ids[i]] = int(cur_p+l)

    # prev_matrix = copy.deepcopy(temp_affinity_matrix)
    # prev_matrix = matrices[layer_max-layer+1]
    temp_affinity_matrix = np.ones((cluster_num, cluster_num))
    for i in range(cluster_num):
        for j in range(cluster_num):
            if j < i:
                sim = 0
                for k in children[cur_p+i]:
                    for h in children[cur_p+j]:
                        sim += matrices[layer_max-layer+1][k][h]
                sim = sim / (len(children[cur_p+i]) * len(children[cur_p+j]))
                temp_affinity_matrix[i][j] = temp_affinity_matrix[j][i] = sim
    
    matrices[layer_max-layer] = copy.deepcopy(temp_affinity_matrix).tolist()

    for i in range(cluster_num):
        children[cur_p+i] = [int(ids[j]) for j in children[cur_p+i]]

    return list(range(cur_p, cur_p+cluster_num))


def get_sub_matrix(matrix, indexs):

    n = len(indexs)
    sub_matrix = np.ones((n,n))
    index2id = {}
    for i in range(n):
        for j in range(n):
            if j < i:
                sub_matrix[i][j] = matrix[indexs[i]][indexs[j]]
                sub_matrix[j][i] = sub_matrix[i][j]


    for i in range(n):
        index2id[i] = indexs[i]


    return sub_matrix, index2id




def node_clustering(all_matrix, matrix, index2globalindex, min_n, depth, index, r_c_num, c_num):
    # r_c_num 岛屿的数量
    # c_num 地区的数量
    if depth == 0:
        n_clusters = r_c_num
        # n_clusters = 3
    else:
        n_clusters = c_num

    model = SpectralClustering(n_clusters = n_clusters, affinity='precomputed', random_state = 0)
    # model = AffinityPropagation(affinity='precomputed', random_state=0)


    n = len(matrix[0])
    articles = index2globalindex.values()
    # print('depth: ', depth)
    # print('node size', len(articles))
    # print('node info', articles)
    node = {'articles': list(articles), 'id': 'depth' + str(depth) + '_i' + str(index) + '_' + str(n) + '_' + str(random.randint(0, 1000000))}
    if n <= min_n:
        return node

    node['children'] = []

    # print('是否有nan', np.isnan(matrix).any())
    # print('是否有inf', np.isinf(matrix).any())

    clustering = model.fit(matrix)
    result = clustering.labels_
    cluster_num = len(set(result))
    print('depth, cluster_num', depth, cluster_num)

    if cluster_num < 2:
        return node

    clusters = [[] for i in range(cluster_num)]

    for i, l in enumerate(result):
        clusters[l].append(index2globalindex[i])
    
    for i in range(len(clusters)):
        sub_matrix, subindex2globalindex = get_sub_matrix(all_matrix, clusters[i])
        node['children'].append(node_clustering(all_matrix, sub_matrix, subindex2globalindex, min_n, depth + 1, i, r_c_num, c_num))
            #继续切分
    
    return node
            


# def hierarchical_clustering(matrix, min_n):

#     n = len(matrix[0])
#     affinity_matrix = np.ones((n,n))
#     for i in range(n):
#         for j in range(n):
#             if j < i:
#                 # print(i, j)
#                 affinity_matrix[i][j] = affinity_matrix[j][i] = -1 * matrix[i][j]
#     # 变成相似矩阵
#     # affinity_matrix 用的是相似矩阵
#     index2index = {}
#     model = AffinityPropagation(affinity='precomputed', random_state = 0)
#     for i in range(n):
#         index2index[i] = i
#     tree = node_clustering(model, affinity_matrix, affinity_matrix, index2index, min_n, 0, 0, c_num)

#     return tree


# def hierarchical_clustering_by_kmeans(matrix, min_n):
#     model = KMeans()

#     for i in range(n):
#         index2index[i] = i
#     tree = node_clustering(model, affinity_matrix, affinity_matrix, index2index, min_n, 0, 0, c_num)

#     return tree


def hierarchical_clustering_spectral(matrix, min_n, r_c_num, c_num):
    n = len(matrix[0])
    affinity_matrix = np.ones((n,n))
    for i in range(n):
        for j in range(n):
            if j < i:
                # print(i, j)
                affinity_matrix[i][j] = affinity_matrix[j][i] =  math.pow(math.e, -1 * matrix[i][j] / 100000000)
    # 变成相似矩阵
    # affinity_matrix 用的是相似矩阵
    # print('matrix ele type', type(affinity_matrix[0][0]))
    index2index = {}

    
    for i in range(n):
        index2index[i] = i

    tree = node_clustering(affinity_matrix, affinity_matrix, index2index, min_n, 0, 0, r_c_num, c_num)

    return tree



def two_steps_clustering():
    # 首先依据，时间，聚类每个cell
    # 然后，依据，相似度，语义，对于cell距离，
    return 




def matrix_clustering(matrix):
    model = AffinityPropagation(affinity='precomputed', random_state=0)
    clustering = model.fit(matrix)
    result = clustering.labels_
    cluster_num = len(set(result))

    print(cluster_num)



    


def words_fre_cal_back(words):
    word_dict = {}
    for word in words:
        word_dict[word] = word_dict.get(word, 0) + 1

    word_items = list(word_dict.items())

    word_items = sorted(word_items, key=lambda x: x[1], reverse=True)

    word_items = word_items[0: 20]
    # print(word_items)

    return [list(a) for a in word_items]




def setLeafToNode(node):
    if not ('children' in node):
        node['leaf_nodes'] = [node['id']]
        return 

    node['leaf_nodes'] = []

    for child in node['children']:
        setLeafToNode(child)
        node['leaf_nodes'] = node['leaf_nodes'] + child['leaf_nodes']

def setEntitiesToNode(node):
    if not ('children' in node):
        return

    entities = {}
    for child in node['children']:
        setEntitiesToNode(child)
        for e in child['entities']:
            if not (e in entities):
                entities[e] = [0, 0]
            entities[e][0] += child['entities'][e][0]
            entities[e][1] += child['entities'][e][1]

    node['entities'] = entities



def setLeafAncestors(node, parent, rid):

    cnt = 0

    if not ('children' in node):
        ancestors = []
        cid = node['id']
        while parent[cid] != rid:
            cnt += 1
            ancestors.append(parent[cid])
            if cnt > 20:
                print('loop wrong')
                break
            cid = parent[cid]
        ancestors.append(rid)
        node['ancestors'] = ancestors[::-1]
        return 

    for child in node['children']:
        setLeafAncestors(child, parent, rid)




    # print(stopwords[0], stopwords[1])


if __name__ == '__main__':
    # print(split_words_from_text("dfdfdf: zdfd's dffd:"))
    print(words_fre_cal(['dfdf', 'dfdf', 'zzz']))