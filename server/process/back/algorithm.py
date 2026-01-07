import copy
import math
from sklearn.cluster import KMeans, SpectralClustering, AffinityPropagation,DBSCAN
from sklearn.datasets import make_blobs
from sklearn.metrics import silhouette_score
import numpy as np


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

def hierarchical_clustering(input_matrix, layers=2, mode='bottom_up'):
    global matrix, root, p, affinity_matrix, parent, children, layer_max, temp_affinity_matrix, matrices


    n = len(input_matrix[0])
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
    for i in range(layers+1):
        matrices.append([])

    for i in range(n+500):
        parent.append(-1)
        children.append([])


    layer_max = layers
    matrix = input_matrix

    # affinity (similarity) matrix for spectral clustering
    affinity_matrix = np.ones((n,n))
    for i in range(n):
        for j in range(n):
            if j < i:
                # affinity_matrix[i][j] = affinity_matrix[j][i] = 1/matrix[i][j]
                affinity_matrix[i][j] = affinity_matrix[j][i] = 1 - matrix[i][j]
    
    if mode == 'top_down':
        root = n
        p = root+1
        nodes = recursive_clustering(list(range(n)), 1)
        children[root] = nodes
        for i in nodes:
            parent[i] = root
    elif mode == 'bottom_up':
        p = n
        matrices[layer_max] = copy.deepcopy(affinity_matrix).tolist()
        # temp_affinity_matrix = copy.deepcopy(affinity_matrix)
        nodes = list(range(n))
        for layer in range(1, layers+1):
            nodes = bottom_up(nodes, layer)
        root = p
        children[root] = [int(node) for node in nodes]
        for i in nodes:
            parent[i] = int(root)

    # 需要记录每个结点，对应的叶子节点集合；以及每个结点，子节点的距离矩阵
    return root, parent, children, matrices

if __name__ == '__main__':

    X = np.array([[1, 1], [2, 1], [1, 0],
               [4, 7], [3, 5], [3, 6]])
    input_matrix = np.zeros((6,6))
    n = len(input_matrix[0])
    for i in range(n):
        for j in range(n):
            if j < i:
                d = dist(X[i],X[j])
                print(d)
                input_matrix[i][j] = input_matrix[j][i] = d
    print(hierarchical_clustering(input_matrix, layers=2))