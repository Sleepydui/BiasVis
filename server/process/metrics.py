# from httpx import head
from sklearn import datasets
# import spacy
from scipy import spatial
import os
from util import with_weight, read_json, date_conversion, write_json,write_csv,read_csv, full_date_conversion
import numpy as np
# from sentence_transformers import SentenceTransformer
import math

entity_dict = {
    'joe': 'joe biden',
    'biden': 'joe biden',
    'donald': 'donald trump',
    'trump': 'donald trump',
    'u.s.': 'america',
    'americans': 'american',
    'us':'america',
    'the united states':'america',
    'pence':'mike pence',
    "harris": "kamala harris",
    "fox news'":'fox news'

    # 'republicans': 'republican',
    # "cnn opinion's": "cnn",
    # "obama": "barack obama",
    # "barrett": "amy coney barrett",
} 

def paragraph_matching(a, b):
    pa = a["Paragraphs"]
    vpa = a["Vectors"]
    la = len(pa)
    pb = b["Paragraphs"]
    vpb = b["Vectors"]
    lb = len(pb)

    threshold = 0.6
    matrix = np.zeros((la, lb))
    for i, va in enumerate(vpa):
        for j, vb in enumerate(vpb):
            sim = content_similarity(va, vb)
            matrix[i][j] = sim
            if sim > threshold:
                matrix[i][j] = 1
                print('-------------------------')
                print(sim, i, j)
                print(pa[i])
                print()
                print(pb[j])
        
    return matrix

def content_similarity(va, vb): 
    c = 0.5*(1 - spatial.distance.cosine(va, vb)) + 0.5 
    # spatial.distance.cosine 余弦距离范围[0, 2]
    # print('content similarity', c)
    return c

def entity_similarity(ea, eb):
    # print(ea)
    # print('--')
    # print(eb)
    inter = set(ea).intersection(set(eb))
    union = set(ea + eb)
    if len(union) == 0:
        return 0

    # print(len(inter), len(union))
    e =  len(inter)/len(union)
    # print('entity similarity', e)
    return e

def temporal_similarity(ta, tb, tl):
    delta = abs((ta-tb).days)
    t =  1 - delta/tl
    # print('temporal similarity', delta)
    return t
# 时间粒度到小时
def temporal_similarity_detail(ta, tb):
    # print(ta, tb)
    ta = full_date_conversion(ta)
    tb = full_date_conversion(tb)
    delta_seconds = abs((ta - tb).total_seconds())
    hours = divmod(delta_seconds, 3600)[0]

    # print(ta, tb)
    # print(hours)
    if hours > 10:
        return 0
    return 1 - hours / 10


def get_date_range(dates):
    min_date = max_date = dates[0]
    for date in dates:
        if date < min_date:
            min_date = date
        elif date > max_date:
            max_date = date

    return abs((max_date-min_date).days)+1

def cal_ave_date(date_array):
    total_seconds = 0
    for date_str in date_array:
        date_obj = full_date_conversion(date_str)
        total_seconds += date_obj.timestamp()

    total_seconds /= len(date_array)

    return total_seconds

def article_similarity(a, b, w1, w2, tl):
    va = a['vector']
    ea = a['entity']
    ta = a['date']
    vb = b['vector']
    eb = b['entity']
    tb = b['date']
    return w1 * content_similarity(va,vb) + w2 * entity_similarity(ea, eb) + (1-w1-w2)*temporal_similarity(ta,tb, tl)

def get_documents_topics(path):
    documents_topics = read_json(path)['documents_topics']
    id2topics = {}

    for d in documents_topics:
        topics = d['topics']
        t_array = [0 for i in range(10)]
        for t in topics:
            t_array[t[0]] = float(t[1])

        id2topics[d['id']] = t_array

    return id2topics





def cal_distance_matrix(data, columns, id2topics, w, w1, w2):
    date_index = columns.index('date')
    entities_index = columns.index('entities')
    cnt_vector_index = columns.index('content_vector')
    hd_vector_index = columns.index('headline_vector')
    id_index = columns.index('id')
    # id2topics = get_documents_topics()


    # data = [preprocess2(t, w, date_index, entities_index, cnt_vector_index, hd_vector_index) for t in data]

    data = [preprocessbyTopics(t, w, date_index, entities_index, id_index, id2topics) for t in data]
    # print(data[0])

    date_range = get_date_range([t['date'] for t in data])
    # print('date range', date_range)

    l = len(data)
    dis_matrix = np.zeros((l,l))
    for i in range(l):
        for j in range(l):
            if j < i:
                dis = 1 - article_similarity(data[i], data[j], w1, w2, date_range)
                dis_matrix[i][j] = dis_matrix[j][i] = int(dis * 100000000)

    return dis_matrix.tolist()



def preprocessbyTopics(a, w, date_index, entities_index, id_index, id2topics):
    vector = id2topics[a[id_index]]
    _entity = a[entities_index]
    entity = []
    for e, type in _entity:
        if e[:3] != 'cnn' and e[:8] != 'fox news':
            entity.append(e)
    date = date_conversion(a[date_index])
    a = {'vector': vector, 'entity': entity, 'date':date}    
    return a


def preprocess2(a, w, date_index, entities_index, cnt_vector_index, hd_vector_index):
    vector = with_weight(a[hd_vector_index], a[cnt_vector_index], w)
    # entity = entity_recognition(a[1]+a[3])
    _entity = a[entities_index]
    entity = []
    for e, type in _entity:
        if e[:3] != 'cnn' and e[:8] != 'fox news':
            entity.append(e)
    date = date_conversion(a[date_index])
    a = {'vector': vector, 'entity': entity, 'date':date}    
    return a





def preprocess(a, w):
    vector = with_weight(a[4], a[5], w)
    # entity = entity_recognition(a[1]+a[3])
    _entity = a[6]
    entity = []
    for e, type in _entity:
        if e[:3] != 'cnn' and e[:8] != 'fox news':
            entity.append(e)
    date = date_conversion(a[0])
    a = {'vector': vector, 'entity': entity, 'date':date}    
    return a

def add_vector(a, b):
    c = []
    for i in range(len(a)):
        c.append(a[i] + b[i])

    return c

def vector_divide_num(a, num):
    if num == 0:
        return a
    c = []
    for i in range(len(a)):
        c.append(a[i] / num)
    return c

def cal_vector_dis(va, vb):
    d = 0
    la = 0
    lb = 0
    for i in range(len(va)):
        d = d + va[i] * vb[i]
        la = la + va[i] * va[i]
        lb = lb + vb[i] * vb[i]
    if la == 0 or lb == 0:
        return 0

    return math.acos(d / math.sqrt(la) / math.sqrt(lb)) * 180 / math.pi


def vector_similarity(v1, v2):
    v1 = np.array(v1)
    v2 = np.array(v2)

    # spatial.distance.cosine 余弦距离范围[0, 2]


def get_similarity(a1, a2):
    # ['id', 'date', 'entities', 'content_vector', 'headline_vector']
    info = {}
    #  { 'h': Math.random(), 'c': Math.random(), 'e': Math.random(), 't': Math.random() }
    info['h'] = content_similarity(a1[4], a2[4])
    info['c'] = content_similarity(a1[3], a2[3])
    info['e'] = entity_similarity(a1[2], a2[2])
    info['t'] = temporal_similarity_detail(a1[1], a2[1])

    return info



if __name__ == '__main__':
    # text = "American voters deserve a leader who is open about what he wants to do, and does it.\n\nUnlike former Vice President Joe Biden, who continues to keep both himself and his radical agenda under wraps, President Trump told voters exactly what he planned to do when he was campaigning for the presidency in 2016 and shocked the political establishment by actually keeping his promises.\n\nDuring his reelection campaign, the president has consistently pledged to protect and expand the policies that have made the American people far more prosperous than ever before, and we can count on him to do that in a second term.\n\nIn 2017, President Trump signed the Tax Cuts and Jobs Act (TCJA), which now serves as the foundation of his economic platform. This tax legislation saves taxpayers an average of $1,400 on their federal taxes every year, expanded the child tax credit from $1,000 to $2,000 per child, and helped create hundreds of thousands of jobs across the entire country."
    # entity_recognition(text)
    # test()
    # print(cal_ave_date(["31-Oct-2020 11:37PM"]))
    print(temporal_similarity_detail('31-Oct-2020 11:37PM', '31-Oct-2020 12:37PM'))
    # preprocess_entities()
    # summarize_entities()
    # compare_entities()
    # preprocess_kazakh_data()
    # kazakh_data_paragraph_match()