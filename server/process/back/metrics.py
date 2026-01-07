from httpx import head
from sklearn import datasets
import spacy
from scipy import spatial
import os
from util import with_weight, read_json, date_conversion, write_json,write_csv,read_csv
import numpy as np
from sentence_transformers import SentenceTransformer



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
    # print('content similarity', c)
    return c

def entity_similarity(ea, eb):
    inter = set(ea).intersection(set(eb))
    union = set(ea + eb)
    if len(union) == 0:
        return 0

    e =  len(inter)/len(union)
    # print('entity similarity', e)
    return e

def temporal_similarity(ta, tb, tl):
    delta = abs((ta-tb).days)
    t =  1 - delta/tl
    # print('temporal similarity', t)
    return t

def article_similarity(a, b, w1, w2, tl):
    va = a['vector']
    ea = a['entity']
    ta = a['date']
    vb = b['vector']
    eb = b['entity']
    tb = b['date']
    return w1*content_similarity(va,vb) + w2*entity_similarity(ea, eb) + (1-w1-w2)*temporal_similarity(ta,tb, tl)

def entity_recognition(text):
    nlp = spacy.load("en_core_web_sm")
    doc = nlp(text)


    entities = {}
    for ent in doc.ents:
        # print(ent)
        entity = ent.text.lower()
        type = ent.label_
            
        if type in ['PERSON', 'NORP', 'ORG', 'GPE', 'LOC']:
            # if entity in entity_dict:
            #     entity = entity_dict[entity]
            # 
            if entity in entities:
                if type in entities[entity]:
                    entities[entity][type] += 1
                else:
                    entities[entity][type] = 1
            else:
                entities[entity] = {type:1}

    output = {}
    for entity in entities:
        dict = entities[entity]
        type = sorted(dict.items(), key=lambda x:x[1], reverse=True)[0][0]
        output[entity]=type

    entities = sorted(output.items(), key=lambda x:x[1], reverse=True)
    
    # print(entities)
    return entities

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

def test():
    dataset = 'capitol'
    if dataset == 'debate':
        data_dir = './data/debates'
        file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')

    data = read_json(file)
    header = data["header"]
    _cnn = data['articles']
    cnn = []
    for a in _cnn:
        url = a[2]
        if 'transcripts.cnn.com' not in url:
            cnn.append(a)    

    write_json({"header": header, "articles": cnn}, file)

def preprocess_entities():
    dataset = 'debate'
    if dataset == 'debate':
        data_dir = './data/debates'
        file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
        # file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')
        # file = os.path.join(data_dir,'2021 United States Capitol attack-FOX.json')

    data = read_json(file)
    header = data["header"][:6]
    header.append('Entities')
    articles = data['articles']
    for i, a in enumerate(articles):
        entity = entity_recognition(a[3])
        articles[i][6] = entity
        if i % 100 == 0:
            print(i)
    data['header'] = header
    data['articles'] = articles
    # data['top_entities'] = get_summarized_entities(articles)
    write_json(data, file)       

def get_summarized_entities():
    dataset = 'debate'
    out_file = ''
    if dataset == 'debate':
        data_dir = '../data/debates'
        file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
        out_file =  os.path.join('../data/debates/entities/','2020 United States presidential debates-CNN.json')
        # file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')
        # out_file = os.path.join('../data/debates/entities/','2020 United States presidential debates-Fox News.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')
        # file = os.path.join(data_dir,'2021 United States Capitol attack-FOX.json')

    data = read_json(file)
    articles = data['articles']

    # entities = {}
    type_entities = {}
    for i, d in enumerate(articles):
        entity = d[6]
        for e, type in entity:
            if type in type_entities:
                if e in type_entities[type]:
                    type_entities[type][e] += 1
                else:
                    type_entities[type][e] = 1
            else:
                type_entities[type] = {}
                type_entities[type][e] = 1

    output = {}

    for type in type_entities:
        entities = type_entities[type]
        entities = sorted(entities.items(), key=lambda x:x[1], reverse=True)
        output[type] = []
        for e in entities[0: 20]:
            output[type].append([e[0], e[1]])

    # data['top_entities'] = output
    # 
    


    write_json(output, out_file)
    # return output.slice(0, )
    # write_csv(output, os.path.join(data_dir,'FoxNews-entities.csv'))
    # write_csv(output, os.path.join(data_dir,'CNN-entities.csv'))

def summarize_entities():
    dataset = 'capitol'
    if dataset == 'debate':
        data_dir = './data/debates'
        # file = os.path.join(data_dir,'2020 United States presidential debates-CNN.json')
        file = os.path.join(data_dir,'2020 United States presidential debates-Fox News.json')
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        # file = os.path.join(data_dir,'2021 United States Capitol attack-CNN.json')
        file = os.path.join(data_dir,'2021 United States Capitol attack-FOX.json')

    _data = read_json(file)["articles"]
    data = []
    mark = {}
    for a in _data:
        temp = a[1].replace(' ', '')
        if temp not in mark:
            mark[temp] = 1
            data.append(a)

    entities = {}
    for i, d in enumerate(data):
        entity = d[6]

        for e, type in entity:
            if e in entities:
                entities[e] += 1
            else:
                entities[e] = 1

    entities = sorted(entities.items(), key=lambda x:x[1], reverse=True)
    output = []
    for e in entities:
        output.append([e[0], e[1]])
    write_csv(output, os.path.join(data_dir,'FoxNews-entities.csv'))
    # write_csv(output, os.path.join(data_dir,'CNN-entities.csv'))

def compare_entities():
    dataset = 'capitol'
    if dataset == 'debate':
        data_dir = './data/debates'
        cnn_num = 836.0
        fox_num = 1046.0
    elif dataset == 'capitol':
        data_dir = './data/capitolattack'
        cnn_num = 3471.0
        fox_num = 2046.0
    file1 = os.path.join(data_dir,'FoxNews-entities.csv')
    file2 = os.path.join(data_dir,'CNN-entities.csv')
    foxnews = read_csv(file1)
    cnn = read_csv(file2)
    f = {}
    c = {}
    for d in foxnews:
        f[d[0]] = int(int(d[1])/fox_num * 1000)
    for d in cnn:
        c[d[0]] = int(int(d[1])/cnn_num * 1000)
    entities = []
    for d in foxnews[:15]:
        entities.append(d[0])
    for d in cnn[:15]:
        entities.append(d[0])
    entities = set(entities)
    entities = sorted(entities, key=lambda x: int(f[x]), reverse=True)

    print(entities)
    output = [['entity', 'foxnews', 'cnn']]
    for entity in entities:
        output.append([entity, f[entity], c[entity]])
    write_csv(output, os.path.join(data_dir,'compare-entities.csv'))

def preprocess_kazakh_data():
    # file = './data/cctv/sputniknews.txt'
    file = './data/cctv/bbc.txt'
    with open(file, 'r', encoding='utf-8') as f:
        _data = f.readlines()
    data = []
    for d in _data:
        if d != '\n':
            data.append(d.strip())

    # print(data)
    model = SentenceTransformer('all-MiniLM-L6-v2')
    vectors = []
    for d in data[4:]:
        vector = model.encode(d).tolist()
        vectors.append(vector)
    output = {'Date': data[1], 'Source': data[0], 'Title':data[3], 'Url': data[2],  'Paragraphs':data[4:], 'Vectors': vectors}
    # write_json(output, './data/cctv/sputniknews.json')
    write_json(output, './data/cctv/bbc.json')

def kazakh_data_paragraph_match():
    sputnik = read_json('./data/cctv/sputniknews.json')
    bbc = read_json('./data/cctv/bbc.json')
    matrix = paragraph_matching(sputnik, bbc)

if __name__ == '__main__':
    # text = "American voters deserve a leader who is open about what he wants to do, and does it.\n\nUnlike former Vice President Joe Biden, who continues to keep both himself and his radical agenda under wraps, President Trump told voters exactly what he planned to do when he was campaigning for the presidency in 2016 and shocked the political establishment by actually keeping his promises.\n\nDuring his reelection campaign, the president has consistently pledged to protect and expand the policies that have made the American people far more prosperous than ever before, and we can count on him to do that in a second term.\n\nIn 2017, President Trump signed the Tax Cuts and Jobs Act (TCJA), which now serves as the foundation of his economic platform. This tax legislation saves taxpayers an average of $1,400 on their federal taxes every year, expanded the child tax credit from $1,000 to $2,000 per child, and helped create hundreds of thousands of jobs across the entire country."
    # entity_recognition(text)
    # test()
    # preprocess_entities()
    # summarize_entities()
    get_summarized_entities()
    # compare_entities()
    # preprocess_kazakh_data()
    # kazakh_data_paragraph_match()


