# coding=utf-8
from typing import List
from flask import Flask, jsonify, render_template,request, current_app, redirect, url_for
import json
import codecs
import csv
import pandas as pd
import os,datetime
import re
import numpy as np
from werkzeug.utils import html, secure_filename
import sys
import traceback
import random
import pymongo
import time
import gridfs
import bson
import urllib
import urllib.request


import math
import re
import datetime
import time

basedir = os.path.abspath(os.path.dirname(__file__)) #"D:\\file\Desktop\coding\Graduation"
app = Flask(__name__)
#client = pymongo.MongoClient("mongodb://127.0.0.1:27017/")
client = pymongo.MongoClient("mongodb://192.168.10.9:27019/")

db = client["nsf_data"]  #数据库
data_from_xml = db["data_from_xml"]    #分表
data_simplified = db["data_simplified"]    #分表
data_with_keywords = db["data_with_keywords"]    #分表

from pymongo import MongoClient
from gridfs import GridFS
import difflib

class GFS(object):
    def __init__(self, file_db,file_table):
        self.file_db = file_db
        self.file_table = file_table

    def createDB(self): #连接数据库，并创建文件数据库与数据表
        client = MongoClient("mongodb://127.0.0.1:27017/")
        db = client[self.file_db]
        file_table = db[self.file_table]
        return (db,file_table)

    def insertFile(self, db, filePath, file_name, query): #将文件存入数据表
        fs = GridFS(db,self.file_table)
        if fs.exists(query):
            print('已经存在该文件')
        else:
            with open(filePath,'rb') as fileObj:
                data = fileObj.read()
                ObjectId = fs.put(data, filename = file_name)
                print(ObjectId)
                fileObj.close()
            return ObjectId

    def getID(self, db, query): #通过文件属性获取文件ID，ID为文件删除、文件读取做准备
        fs=GridFS(db, self.file_table)
        ObjectId = fs.find_one(query)._id
        return ObjectId

    def getFile(self,db,id): #获取文件属性，并读出二进制数据至内存
        fs = GridFS(db, self.file_table)
        gf=fs.get(id)
        bdata=gf.read() #二进制数据
        print(json.loads(bdata))
        attri={} #文件属性信息
        attri['chunk_size']=gf.chunk_size
        attri['length']=gf.length
        attri["upload_date"] = gf.upload_date
        attri["filename"] = gf.filename
        attri['md5']=gf.md5
        return (bdata, attri)

    def listFile(self,db): #列出所有文件名
        fs = GridFS(db, self.file_table)
        gf = fs.list()

    # def findFile(self,db,file_table): #列出所有文件二进制数据
    #     fs = GridFS(db, table)
    #     for file in fs.find():
    #         bdata=file.read()

    def write_2_disk(self,bdata, attri): #将二进制数据存入磁盘
        name = "get_"+attri['filename']
        if name:
            output = open(name, 'wb')
        output.write(bdata)
        output.close()
        print("fetch ok!")

    def remove(self,db,id): #文件数据库中数据的删除
        fs = GridFS(db, self.file_table)
        fs.delete(id) #只能是id

def add_folder(path_name):
    folder_path = os.path.join(basedir,  path_name)
    file_name = os.listdir(folder_path)
    #data = {}
    for j in range(0, len(file_name)):
        file_path = os.path.join(basedir, folder_path, file_name[j])
        if os.path.isfile(file_path):
            #with open(file_path, 'r', encoding='utf-8') as f:
            #items = json.loads(f.read())
            name = os.path.splitext(file_name[j])[0]
            #data[name] = items
            print(name)
            gfs=GFS('nsf_data','data_simplified')
            (file_db, fileTable) = gfs.createDB() #创建数据库与数据表
            query = {'filename': name}
            id=gfs.insertFile(file_db, file_path, name, query) #插入文件

            #id=gfs.getID(file_db,query)
            #(bdata,attri)=gfs.getFile(file_db,id) #查询并获取文件信息至内存
            #gfs.write_2_disk(bdata,attri) #写入磁盘
            #gfs.remove(file_db,id) #删除数据库中文件
    #write_database(path_name, data)

def write_database(collection, data):
    for item in data:
        collection.insert_one(item)

def add_folder1(path_name, flag):
    folder_path = os.path.join(basedir,  path_name)
    file_name = os.listdir(folder_path)
    database_name = "NSF_" + path_name
    db = client[database_name]  #数据库
    #data = {}
    for j in range(0, len(file_name)):
        file_path = os.path.join(basedir, folder_path, file_name[j])
        if os.path.isfile(file_path):
            name = path_name + "_" + os.path.splitext(file_name[j])[0]
            #if name != "2018":
            #    continue
            #print("data")
            collection_name = name
            collection = db[collection_name]
            if flag == "json":
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.loads(f.read())
                    for item in data:
                        if item['关键词']:
                            collection.insert_one(item)
                        else:
                            print(item)
                    #write_database(collection, data)
            else:
                data_csv = pd.read_csv(file_path)
                for index, row in data_csv.iterrows():
                    dict_row = row.to_dict()
                    collection.insert_one(dict_row)
        print(collection_name)

@app.route('/data/data_with_keywords_csv', methods=['GET'])
def get_data_with_keywords_csv():
    DataSet = request.args.get('DataSet')  # request.args 是全部参数的字典
    target = request.args.get('target')  # request.args 是全部参数的字典
    thisYear = request.args.get('thisYear')  # request.args 是全部参数的字典
    if DataSet =="PKU":
        scene_flow = []
        file_path = os.path.join(basedir, DataSet, target, thisYear + '.csv')
        data_csv = pd.read_csv(file_path)
        for index, row in data_csv.iterrows():
            dict_row = row.to_dict()
            scene_flow.append(dict_row)
    else:
        print(DataSet + '_' + target + '_' + thisYear)
        db = client[DataSet + '_' + target]
        collection = db[target + '_' + thisYear]
        myquery = {} # 查询条件
        scene_flow = list(collection.find(myquery,{'_id':0,  '项目批准号':0, '序号':0 , '项目类别':0, '开始日期':0, '结题日期':0}))
    result = json.dumps(scene_flow)
    #print(result)
    return result

@app.route('/data/keyword', methods=['GET'])
def get_keyword():
    DataSet = request.args.get('DataSet')  # request.args 是全部参数的字典
    target = request.args.get('target')  # request.args 是全部参数的字典
    thisYear = request.args.get('thisYear')  # request.args 是全部参数的字典
    if DataSet =="PKU":
        file_path = os.path.join(basedir, DataSet, target, thisYear + '.json')
    else:
        file_path = os.path.join(basedir, target, thisYear + '.json')
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/data/pivot', methods=['GET'])
def get_pivot():
    DataSet = request.args.get('DataSet')  # request.args 是全部参数的字典
    target = request.args.get('target')  # request.args 是全部参数的字典
    thisYear = request.args.get('thisYear')  # request.args 是全部参数的字典
    if DataSet =="PKU":
        file_path = os.path.join(basedir, DataSet, target,  thisYear + '.json')
    else:
        file_path = os.path.join(basedir, target, thisYear + '.json')
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/data/get_chinavis_short_data', methods=['GET'])
def get_chinavis_short_data():
	url = "http://www.chinavis.org/2021/register/list_users_2021_list_hjdklsaSguiOPufiMas45sad.php"
	x = urllib.request.urlopen(url)
	raw_data = x.read()
	encoding = x.info().get_content_charset('utf8')  # JSON default
	html = raw_data.decode(encoding)
	result = []
	short = []
	colummns = ["注册编号", "姓名", "单位", "二级单位","职称","职务","研究方向","Email","联系电话","参与类型","参与日期","注册类型","是否分享联系信息","是否参加晚宴","是否参加课程","会员号","发票抬头","税号", "信息来源","备注","注册时间"]
	person_finditer = re.finditer(r"<tr>(.*?)</tr>", html)
	ID = -1
	for i in person_finditer:
		person = i.group()
		content_finditer = re.finditer(r"<td>(.*?)</td>", person)
		cnt = 0
		item = {}
		short_item = {}
		for j in content_finditer:
			value = j.group().replace("<td>", "").replace("</td>", "")
			item[colummns[cnt]] = value
			cnt += 1
		if item["单位"] not in ["dasda","ggghj","test"]:
			ID += 1
			short_item["name"] = "people" + str(ID)
			short_item["danwei"] = item["单位"]
			if item["单位"]  == "中国科学院" or item["单位"]  == "中科院":
				short_item["danwei"] = item["单位"] + item["二级单位"]
			short_item["type"] = item["注册类型"]
			result.append(item)
			short.append(short_item)
	return json.dumps(short)

@app.route('/data/get_summer_short_data', methods=['GET'])
def get_summer_short_data():
	url = "http://www.chinavis.org/s21/register/list_users_baeb8afahWah1ahv.php?password=summer2021,"
	x = urllib.request.urlopen(url)
	raw_data = x.read()
	encoding = x.info().get_content_charset('utf8')  # JSON default
	html = raw_data.decode(encoding).replace("\n", "")
	result = []
	short = []
	colummns = ["注册编号","姓名","单位","二级单位","职称类型","职称","职务","背景类型","研究方向","Email","联系电话","微信号","注册类型","个人简历","科研经历、成果","推荐人1姓名","推荐人1 Email","推荐人1单位","推荐人1职称","推荐人2姓名","推荐人2 Email","推荐人2单位","推荐人2职称","注册时间","证件号"]
	person_finditer = re.finditer(r"<tr>(.*?)</tr>", html)
	ID = -1
	for i in person_finditer:
		person = i.group()
		content_finditer = re.finditer(r"<td>(.*?)</td>", person)
		cnt = 0
		item = {}
		short_item = {}
		ID += 1
		for j in content_finditer:
			value = j.group().replace("<td>", "").replace("</td>", "")
			item[colummns[cnt]] = value
			cnt += 1
		if(cnt == 0 ): continue
		short_item["name"] = "people" + str(ID)
		short_item["danwei"] = item["单位"]
		short_item["type"] = item["注册类型"]
		result.append(item)
		short.append(short_item)
	return json.dumps(short)



from nltk.tokenize.punkt import PunktSentenceTokenizer, PunktParameters
punkt_param = PunktParameters()
abbreviation = ['i.e', 'bldg. Abila']
punkt_param.abbrev_types = set(abbreviation)
tokenizer = PunktSentenceTokenizer(punkt_param)

def cut_sentences(content):
    if isinstance(content, list):
        content = content[0]
    sentences =  tokenizer.tokenize(content)
    return adjust_sentences(sentences)

def cut_sentences1(content):
	# 结束符号，包含中文和英文的
	end_flag = ['?', '!', ':', '.', '？', '！', '。', '…']

	content_len = len(content)
	sentences = []
	tmp_char = ''
	for idx, char in enumerate(content):
		# 拼接字符
		tmp_char += char
		# 判断是否已经到了最后一位
		if (idx + 1) == content_len:
			tmp_char = tmp_char.strip().rstrip()
			if tmp_char != "":
				sentences.append(tmp_char)
			break

		# 判断此字符是否为结束符号
		if char in end_flag:
			# 再判断下一个字符是否为结束符号，如果不是结束符号，则切分句子
			next_idx = idx + 1
			if not content[next_idx] in end_flag:
				tmp_char = tmp_char.strip().rstrip()
				if tmp_char != "":
				    sentences.append(tmp_char)
				tmp_char = ''
	return adjust_sentences(sentences)

def adjust_sentences(sentences):
	if len(sentences) == 1:
		return sentences
	adjust = []
	last = sentences[0]
	for i in range(1, len(sentences)):
		if len(sentences[i].split(' ')) < 6:
			last += sentences[i]
		else:
			adjust.append(last)
			last = sentences[i]
	adjust.append(last)
	return adjust

def compute_cosine(text_a, text_b):
    # 找单词及词频
    words1 = text_a.split(' ')
    words2 = text_b.split(' ')
    # print(words1)
    words1_dict = {}
    words2_dict = {}
    for word in words1:
        # word = word.strip(",.?!;")
        word = re.sub('[^a-zA-Z]', '', word)
        word = word.lower()
        # print(word)
        if word != '' and word in words1_dict:
            num = words1_dict[word]
            words1_dict[word] = num + 1
        elif word != '':
            words1_dict[word] = 1
        else:
            continue
    for word in words2:
        # word = word.strip(",.?!;")
        word = re.sub('[^a-zA-Z]', '', word)
        word = word.lower()
        if word != '' and word in words2_dict:
            num = words2_dict[word]
            words2_dict[word] = num + 1
        elif word != '':
            words2_dict[word] = 1
        else:
            continue

    dic1 = sorted(words1_dict.items(), key=lambda asd: asd[1], reverse=True)
    dic2 = sorted(words2_dict.items(), key=lambda asd: asd[1], reverse=True)

    # 得到词向量
    words_key = []
    for i in range(len(dic1)):
        words_key.append(dic1[i][0])  # 向数组中添加元素
    for i in range(len(dic2)):
        if dic2[i][0] in words_key:
            pass
        else:  # 合并
            words_key.append(dic2[i][0])
    # print(words_key)
    vect1 = []
    vect2 = []
    for word in words_key:
        if word in words1_dict:
            vect1.append(words1_dict[word])
        else:
            vect1.append(0)
        if word in words2_dict:
            vect2.append(words2_dict[word])
        else:
            vect2.append(0)
    # print(vect1)
    # print(vect2)

    # 计算余弦相似度
    sum = 0
    sq1 = 0
    sq2 = 0
    for i in range(len(vect1)):
        sum += vect1[i] * vect2[i]
        sq1 += pow(vect1[i], 2)
        sq2 += pow(vect2[i], 2)
    try:
        result = round(float(sum) / (math.sqrt(sq1) * math.sqrt(sq2)), 2)
    except ZeroDivisionError:
        result = 0.0
    # print(result)
    return result

move_in_pattern = re.compile(r"((?P<pre>[a-zA-Z0-9]*)<(?P<label>(Added|Deleted|Changed))>(?P<content>[^<>]*?)</(Added|Deleted|Changed)>(?P<post>[a-zA-Z0-9]*))")
move_out_pattern = re.compile(r"(<(?P<label>(Added|Deleted|Changed))>(?P<pre>\s*)(?P<content>[^<>]*?)(?P<post>\s*)</(Added|Deleted|Changed)>)")
combine_pattern = re.compile(r"<(?P<label1>(Added|Deleted|Changed))>(?P<content1>([^<>]*?))</(Added|Deleted|Changed)>(?P<space>\s*)<(?P<label2>(Added|Deleted|Changed))>(?P<content2>([^<>]*?))</(Added|Deleted|Changed)>")
useless_pattern = re.compile(r"<(Added|Deleted|Changed)>(a|the|is|was|are|were|of|if|it|its|which|who)</(Added|Deleted|Changed)>",re.IGNORECASE)
def move_letter_into_label(text: str):
    def move_in(n):
        pre = n.group("pre") if n.group("pre") != None else ""
        label = n.group("label")
        post = n.group("post") if n.group("post") != None else ""
        content = n.group("content")
        return "<"+label+">" + pre + content + post + "</" + label + ">"

    clean_text = move_in_pattern.sub(move_in, text)
    return clean_text

def move_space_out_label(text: str):
    def move_out(n):
        pre = n.group("pre") if n.group("pre") != None else ""
        label = n.group("label")
        post = n.group("post") if n.group("post") != None else ""
        content = n.group("content")
        return pre + "<"+label+">" + content + "</" + label + ">" + post

    clean_text = move_out_pattern.sub(move_out, text)
    return clean_text

def combine_continue_labels(text: str): #经过前面的处理，不存在label + 单词 + label的情况，一定是连续的或中间有空格
    def combine(n):
        label1 = n.group("label1")
        label2 = n.group("label2")
        space = n.group("space") if n.group("space") != None else ""
        content1 = n.group("content1")
        content2 = n.group("content2")
        # print("label1:" + label1 + "  label2:" + label2)
        # print(content1)
        if label1 == label2:
            return "<" + label1 + ">" + content1 + space + content2 + "</" + label1 + ">"
        else:
            return "<Changed>" + content1 + space + content2 + "</Changed>"

    # print(text)
    while (combine_pattern.search(text) != None):
        text = combine_pattern.sub(combine, text, 0)
        # print(text)
    return text

def remove_useless_words(text: str):
    return useless_pattern.sub(r"\2", text)

def find_diff(text1, text2):
    if json.dumps(text1) == '[""]' and len(text2) == 1:
        return ["<Deleted>" + text2[0] + "</Deleted>"], ["<Added>" + text2[0] + "</Added>"]
    if json.dumps(text2) == '[""]' and len(text1) == 1:
        return ["<Added>" + text1[0] + "</Added>"], ["<Deleted>" + text1[0] + "</Deleted>"]
    d = difflib.Differ()
    diff = d.compare(text1, text2)
    # print('\n'.join(list(diff)))
    diff = ('\n'.join(list(diff))).split("\n")
    length = len(diff)
    # d = difflib.HtmlDiff()
    # htmlContent = d.make_file(text1, text2)
    # with open('diff.html', 'w') as f:
    #     f.write(htmlContent)
    # print("-----------------")
    text1_diff = []
    text2_diff = []
    for i in range(0, length):
        if diff[i] == "":   # TODO：完全相同怎么办
            continue
        if diff[i][0] == "?":
            continue
        str_result = ""
        text = diff[i][2:]
        if (i + 1 < length) and diff[i+1][0] == "?":
            flag = diff[i+1][2:]
            this_flag = " "
            flag = flag.rstrip('\n') + " " * max(0, len(text) - len(flag)) + '\n'
            for j in range(0, len(text)):
                if flag[j] == this_flag:
                    str_result += text[j]
                else:
                    if this_flag == "+":
                        str_result += "</Added>"
                    elif this_flag == "-":
                        str_result += "</Deleted>"
                    elif this_flag == "^":
                        str_result += "</Changed>"
                    if flag[j] == "+":
                        str_result += "<Added>" + text[j]
                        this_flag = "+"
                    elif flag[j] == "-":
                        str_result += "<Deleted>" + text[j]
                        this_flag = "-"
                    elif flag[j] == "^":
                        str_result += "<Changed>" + text[j]
                        this_flag = "^"
                    elif flag[j] == " ":
                        this_flag = " "
                        str_result += text[j]
            # if this_flag == "+":
            #     str_result += "</Added>"
            # elif this_flag == "-":
            #     str_result += "</Deleted>"
            # elif this_flag == "^":
            #     str_result += "</Changed>"
        else:
            str_result = text
            # if diff[i][0] == "+":
            #     str_result = "<Added>" + text + "</Added>"
            # else:
            #     str_result = "<Deleted>" + text + "</Deleted>"
        str_result = move_space_out_label(str_result)
        str_result = move_letter_into_label(str_result)
        str_result = combine_continue_labels(str_result)
        str_result = remove_useless_words(str_result)
        if diff[i][0] == "+":
            text2_diff.append(str_result)
        else:
            text1_diff.append(str_result)
    # print('\n'.join(text1_diff))
    # print('\n'.join(text2_diff))
    if len(text1_diff) == 0:
        text1_diff = text1
    if len(text2_diff) == 0:
        text2_diff = text2
    return text1_diff, text2_diff

def find_align(texts):
    # cut_texts = sorted(list(map(lambda x: cut_sentences(x), texts)), key = lambda x:len(x), reverse=True)
    cut_texts = list(map(lambda x: cut_sentences(x), texts))
    text1 = cut_texts[0]
    text2 = cut_texts[1]
    L1 = len(text1)
    L2 = len(text2)
    text1_align = []
    text2_align = []
    last_match = 0
    for j in range(0, L2):
        max_similaraty = 0
        max_index = 0
        for i in range(last_match, L1):
            print(text1[i])
            print(text2[j])
            similaraty = compute_cosine(text1[i], text2[j])
            print(similaraty)
            if similaraty > max_similaraty:
                max_similaraty = similaraty
                max_index = i
        # print(max_index)
        print("max: " + str(max_index))
        print("\n")
        for k in range(0, max(0, max_index - last_match - 1)):
            text2_align.append("")
        text2_align.append(text2[j])
        last_match = len(text2_align) - 1       # 若最大的在前面已经匹配，则不能再配对了
    text1_align = text1
    print("-----------text1--------------")
    for i in text1_align:
        print(i)
    print("-----------text2--------------")
    for j in text2_align:
        print(j)


model_path = './bert/0_BERT'
import scipy.spatial
# from pytorch_transformers import BertModel
from sentence_transformers import SentenceTransformer
# embedder = SentenceTransformer('sbert.net_models_bert-base-nli-mean-tokens')
embedder = SentenceTransformer(model_path)
# embedder = BertModel.from_pretrained(model_path)


def two_text_align(text1, text2):
    L1 = len(text1)
    L2 = len(text2)
    text1_mark = [False] * L1
    text1_align = []
    text2_align = []
    
    # 语料基准实例
    corpus = text1
    corpus_embeddings = embedder.encode(corpus)
    # 待查询的句子
    queries = text2
    query_embeddings = embedder.encode(queries)

    # 对于每个句子，使用余弦相似度查询最接近的5个句子
    closest_n = 5
    last_match = 0
    supplement = 0
    for query, query_embedding in zip(queries, query_embeddings):
        distances = scipy.spatial.distance.cdist([query_embedding], corpus_embeddings, "cosine")[0]
        # 按照距离逆序
        results = zip(range(len(distances)), distances)
        results = sorted(results, key=lambda x: x[1])
        # print("\n\n======================\n\n")
        # print("Query:", query)
        # print("\nTop 5 most similar sentences in corpus:")
        # for idx, distance in results[0:closest_n]:
        #     print(corpus[idx].strip(), "(Cosine Score: %.4f)" % (1-distance))

        for idx, distance in results[0:closest_n]:
            if 1-distance < 0.55:  #找不到相似的，不对齐
                text1_align.append({'text': "", 'score': 0})
                text2_align.append({'text': query.strip().rstrip(), 'score': 0})
                break
            if (text1_mark[idx] == False):
                # print(corpus[idx].strip(), "(Score: %.4f)" % (1-distance))
                for k in range(last_match, idx + 1): # 向后对齐，前面的全部不能匹配
                    if text1_mark[k] == False:
                        text1_align.append({'text': corpus[k].strip().rstrip(), 'score': (1-distance) if k == idx else 0})
                        text1_mark[k] = True
                for k in range(last_match, idx):
                    text2_align.append({'text': '', 'score': 0})
                    last_match += 1
                text2_align.append({'text': query.strip().rstrip(), 'score': (1-distance)})
                last_match += 1
                break

    text1_adjust_record =[]
    for k in range(0, L1):
        if text1_mark[k] == False:
            text1_align.append({'text': corpus[k].strip().rstrip(), 'score': 0})
            text2_align.append({'text': '', 'score': 0})
            text1_mark[k] = True
    for k in range(0, len(text1_align)):    # 如果text1 比 text2长要补上，text2更长的情况在上面已遍历完全
        if text1_align[k]["text"] == "":
            text1_adjust_record.append(True)
        else:
            text1_adjust_record.append(False)

    return text1_align, text2_align, text1_adjust_record

def merge_align(aligns):
    """
    input: lsit[list]
    return :list
    合并所有的对齐文本成数组
    """
    length = len(aligns[0])
    arr = [{'text': '', 'score': 0}] * length
    for i in range(0, length):
        for j in range(0, len(aligns)):
            if aligns[j][i]["text"] != "":
                arr[i] = aligns[j][i]["text"]
                break
    return arr

def adjust_align(aligns, adjust_record):
    new_aligns = []
    for i in range(0, len(aligns)):
        cnt = 0
        arr = []
        for j in range(0, len(adjust_record)):
            if adjust_record[j] == True:
                arr.append({'text': '', 'score': 0})
            else:
                arr.append(aligns[i][cnt])
                cnt += 1
        new_aligns.append(arr)
    return new_aligns

# 修改为只支持两个文本的比较
def find_align1(texts):
    # cut_texts = sorted(list(map(lambda x: cut_sentences(x), texts)), key = lambda x:len(x), reverse=True)
    cut_texts = list(map(lambda x: cut_sentences(x), texts))
    if len(cut_texts[0]) < len(cut_texts[1]):
        isChange = True
        text1 = cut_texts[0]
        text2 = cut_texts[1]
    else:
        isChange = False
        text1 = cut_texts[1]
        text2 = cut_texts[0]
    texts_num = len(cut_texts)
    
    text1_align, text2_align, adjust_record = two_text_align(text1, text2)
    aligns = [text1_align, text2_align]
    # for k in range(2, texts_num):
    #     text1 = merge_align(aligns)
    #     text2 = cut_texts[k]
    #     text1_align, text2_align, adjust_record = two_text_align(text1, text2)
    #     aligns = adjust_align(aligns, adjust_record)    # 得分都是和第一个对齐基准的相似度
    #     aligns.append(text2_align)

    # 根据其他对齐文本的相似度， 调整第一个基准的得分
    # for i in range(0, len(aligns[0])):
    #     sum = 0
    #     cnt = 0
    #     for j in range(1, len(aligns)):
    #         if aligns[j][i]["score"] != 0:
    #             sum += aligns[j][i]["score"]
    #             cnt += 1
    #     aligns[0][i]["score"] = sum / cnt if cnt != 0 else 0

    #
    # for i in range(0,len(aligns)):
    #     print("-----------text"+ str(i) +"--------------")
    #     for j in aligns[i]:
    #         print(j["text"])
    if isChange:
        aligns = [text2_align, text1_align]
    return aligns

# 如果使用需要修改按照长度排序才正确
@app.route('/data/get_align', methods=['GET'])
def get_align():
    try:
        texts = list(dict(request.args).values())  # request.args 是全部参数的字典
        aligns = find_align1(texts)
        # aligns = [[{'text': 'Yesterday, as they have each June 19th for the past three years supporters of Protectors of Kronos rallied demanding much the same as they have in the past fourteen years:', 'score': 0.8949524755627714}, {'text': 'an end to the corruption of the Kronos government officials and the cleanup of the toxic waste dump that has become the Tiskele River near Elodis.', 'score': 0.9172511974793348}, {'text': "The rally which took place at several venues across the city, including in front of President Kapelou's publically-owned home and in front of the Abila capital building.", 'score': 0.9097153415054278}, {'text': 'The citizens gathered hoping their voices would be heard by their elected officials.', 'score': 0.9240694347896643}, {'text': "They handed out information on flyers printed and donated by local businesses about the lifestyle incongruities between today's elected officials and those of a few years ago.", 'score': 0.8409631384603878}, {'text': 'Demonstrators held posters of POK martyrs and chanted for social and economic parity, while black-clad members of the Abila Police formed faceless lines of shields, batons and side arms surrounding the crowds.', 'score': 0.8753610038050613}, {'text': "On everyone's mind was the question:", 'score': 0.6969123511368277}, {'text': 'Who brings a gun to a peaceful sit in?', 'score': 0.9152611408457153}, {'text': 'The rally had been publicized as a peaceful gathering of citizens to bring their concerns to the public consciousness.', 'score': 0.769551553313243}, {'text': 'The most dangerous item in their hands was a picture of a sweet-faced ten year dead old girl - Juliana Vann who died in 1998 of cancer caused by the benzene in her drinking water.', 'score': 0.9812367955241207}, {'text': 'Why did the Kronos government feel the need to send a police brute squad?', 'score': 0.9234213829606203}, {'text': 'Despite these heavy-handed efforts, as groups of people slipped through the barricades and moved through the streets to bring their message to the citizens of Kronos.', 'score': 0.9487794488785496}, {'text': 'Flyers bringing messages of truth and justice were left on park benches, in coffee houses and on light poles.', 'score': 0}, {'text': 'How can these officials - hypothetically getting by on public salaries - afford the second homes, large boats and luxury automobiles they flaunt?', 'score': 0.5013383436346268}, {'text': '', 'score': 0}, {'text': '', 'score': 0.5584700390999311}, {'text': '', 'score': 0.5073916230724659}, {'text': '', 'score': 0.9633247786592286}, {'text': '', 'score': 0.6453433778536161}, {'text': '', 'score': 0.7610854929682525}, {'text': '', 'score': 0}], [{'text': 'Yesterday, since they have collected each 19 June for the past three years defenders of guards of Kronos much requiring same if they have in the past the fourteen years:', 'score': 0.9031959695433958, 'diff': ['Yesterday, <Added>since</Added> they have <Added>collected</Added> each <Added>19</Added> June for the past three years <Changed>defenders</Changed> of <Changed>guards</Changed> of Kronos much <Changed>requiring</Changed> same if they have in the past the fourteen years:']}, {'text': 'an end to the corruption of the Kronos government civil servants and the cleaning turn of the toxic afvalstortplaats which the river Tiskele has become near Elodis.', 'score': 0.9380039050021451, 'diff': ['<Added>an end to the corruption of the Kronos government civil servants and the cleaning turn of the toxic afvalstortplaats which the river Tiskele has become near Elodis.</Added>']}, {'text': "The collection which took place at different venues concerning the city, which for publicly-owned include the house of president Kapelou's and for the head bldg.", 'score': 0.85436357502393, 'diff': ["<Added>The collection which took place at different venues concerning the city, which for publicly-owned include the house of president Kapelou's and for the head bldg.</Added>"]}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': 'Abila.', 'score': 0.47259848531480975, 'diff': ['<Added>Abila.</Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': 'The citizens collected hoping their votes by their preferred civil servants are heard.', 'score': 0.5928676814524017, 'diff': ['<Added>The citizens collected hoping their votes by their preferred civil servants are heard.</Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': 'They distributed information on aviators who by local ventures over the life style absurd present between the preferred civil servants of today and which of a couple year is pressed and is given suffered.', 'score': 0.5013383436346268, 'diff': ['<Added>They distributed information on aviators who by local ventures over the life style absurd present between the preferred civil servants of today and which of a couple year is pressed and is given suffered.</Added>']}, {'text': 'On everyone the opinion the question was:', 'score': 0, 'diff': ['<Added>On everyone the opinion the question was:</Added>']}, {'text': 'WHO brings a gun to peacefully present is?', 'score': 0, 'diff': ['<Added>WHO brings a gun to peacefully present is?</Added>']}, {'text': 'The collection make had been confessed as itself peaceful collecting citizens their bring care to the public conscience.', 'score': 0, 'diff': ['<Added>The collection make had been confessed as itself peaceful collecting citizens their bring care to the public conscience.</Added>']}, {'text': 'The most dangerous point in their hands a picture of little girl of ten years - Juliana Vann which died in 1998, of cancer which is caused by the benzene in its drinking water.', 'score': 0, 'diff': ['<Added>The most dangerous point in their hands a picture of little girl of ten years - Juliana Vann which died in 1998, of cancer which is caused by the benzene in its drinking water.</Added>']}, {'text': 'The aviators who report of truth and justice to bring became to leave on park banks, in coffee houses and on light Poland.', 'score': 0, 'diff': ['<Added>The aviators who report of truth and justice to bring became to leave on park banks, in coffee houses and on light Poland.</Added>']}, {'text': 'How can these civil servants can those - hypothetical become on public salaries - second houses, the large boats and the luxury autos they flaunt permit themselves?', 'score': 0, 'diff': ['<Added>How can these civil servants can those - hypothetical become on public salaries - second houses, the large boats and the luxury autos they flaunt permit themselves?</Added>']}, {'text': '', 'score': 0, 'diff': []}], [{'text': 'Yesterday, because they more or less even have each June 19 during the three last years of defenders of the guards of Kronos gathered requiring as they have in fourteen last years:', 'score': 0.8865943883714679, 'diff': ['<Added>Yesterday, because they more or less even have each June 19 during the three last years of defenders of the guards of Kronos gathered requiring as they have in fourteen last years:</Added>']}, {'text': 'an end with the corruption of the civils servant of government of Kronos and the cleaning of the toxic loss empty which became the river of Tiskele close to Elodis.', 'score': 0.8730760522274509, 'diff': ['<Added>an end with the corruption of the civils servant of government of Kronos and the cleaning of the toxic loss empty which became the river of Tiskele close to Elodis.</Added>']}, {'text': 'The gathering which took place with several place of appointment through the city, including in front of the publically-had house of the President Kapelou and in front of the capital building of Abila.', 'score': 0.9281365749116154, 'diff': ['<Added>The gathering which took place with several place of appointment through the city, including in front of the publically-had house of the President Kapelou and in front of the capital building of Abila.</Added>']}, {'text': 'The citizens collected to hope that their voices would be heard by their elected civils servant.', 'score': 0.9490308175573867, 'diff': ['The citizens <Changed>collected to hope that</Changed> their voices would be heard by their elected <Changed>civils servant</Changed>.']}, {'text': 'They distribueré information on insects printed and given by local companies about incongruities of life style between the civils servant elected of today and those few years ago.', 'score': 0.790658138974626, 'diff': ['<Added>They distribueré information on insects printed and given by local companies about incongruities of life style between the civils servant elected of today and those few years ago.</Added>']}, {'text': 'The demonstrators held of the posters of martyrdoms of POK and sang for the social and economic parity, whereas the black-plated members of the police force of Abila formed the lines without face of the shields, the sticks and the side arms surrounding crowd.', 'score': 0.8839473462550219, 'diff': ['<Added>The demonstrators held of the posters of martyrdoms of POK and sang for the social and economic parity, whereas the black-plated members of the police force of Abila formed the lines without face of the shields, the sticks and the side arms surrounding crowd.</Added>']}, {'text': 'On each one the spirit was the question:', 'score': 0.7725576336427231, 'diff': ['<Added>On each one the spirit was the question:</Added>']}, {'text': 'Who brings a gun to peaceful rests inside?', 'score': 0.9152611408457153, 'diff': ['Who brings a gun to peaceful <Added>rests inside</Added>?']}, {'text': 'The gathering had been given publicity like peaceful meeting of the citizens to bring their concern to the public conscience.', 'score': 0.9462354251740843, 'diff': ['<Added>The gathering had been given publicity like peaceful meeting of the citizens to bring their concern to the public conscience.</Added>']}, {'text': 'The most dangerous article in their hands was an image of a dead maid ten years old nice - Juliana Vann which died in 1998 of the cancer caused by benzene in its drinking water.', 'score': 0.9812367955241207, 'diff': ['The most dangerous <Changed>article</Changed> in their hands was <Changed>an image</Changed> of a <Changed>dead maid</Changed> ten <Changed>years</Changed> old <Changed>nice</Changed> - Juliana Vann which died in 1998 of the cancer caused by benzene in its drinking water.']}, {'text': 'Why the government of Kronos did feel the need for sending the police force group of rough?', 'score': 0.9234213829606203, 'diff': ['<Added>Why the government of Kronos did feel the need for sending the police force group of rough?</Added>']}, {'text': 'In spite of these awkward efforts, as the groups of people slipped by the barricades and moved by the streets to bring their message to the citizens of Kronos.', 'score': 0.9487794488785496, 'diff': ['<Changed>In</Changed> spite of these <Changed>awkward</Changed> efforts, as the groups of people slipped <Changed>by</Changed> the barricades and moved <Changed>by</Changed> the streets to bring their message to the citizens of Kronos.']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': []}, {'text': '', 'score': 0, 'diff': []}, {'text': '', 'score': 0, 'diff': []}, {'text': '', 'score': 0, 'diff': []}, {'text': 'Insects bringing of the messages of the truth and justice were left on the park puts except play, in coffees and on the light posts.', 'score': 0.6453433778536161, 'diff': ['<Added>Insects bringing of the messages of the truth and justice were left on the park puts except play, in coffees and on the light posts.</Added>']}, {'text': 'How can these civils servant - hypothetically obtaining near on public wages - allow the second homes, the large boats and the cars of luxury which they post?', 'score': 0.9384740104633953, 'diff': ['<Added>How can these civils servant - hypothetically obtaining near on public wages - allow the second homes, the large boats and the cars of luxury which they post?</Added>']}, {'text': '', 'score': 0, 'diff': []}], [{'text': 'Yesterday, because they have each 19 of June by last the three years of those in favor of the reunited protectors of Kronos demanding much just as they are in the last fourteen years old:', 'score': 0.8950670687734503, 'diff': ['<Added>Yesterday, because they have each 19 of June by last the three years of those in favor of the reunited protectors of Kronos demanding much just as they are in the last fourteen years old:</Added>']}, {'text': 'a end to the corruption of the officials of the government of Kronos and the cleaning of the toxic sweepings unloads that it has become the river of Tiskele near Elodis.', 'score': 0.9406736352084082, 'diff': ['a end to the corruption of the <Changed>officials of the</Changed> government of <Changed>Kronos</Changed> and the <Changed>cleaning</Changed> of the toxic <Added>sweepings unloads that it</Added> has become the <Added>river of</Added> Tiskele near Elodis.']}, {'text': 'The meeting that happened in several places through the city, including in front of publically-had home of president Kapelou and the capital building of Abila.', 'score': 0.9466458745807378, 'diff': ['<Added>The meeting that happened in several places through the city, including in front of publically-had home of president Kapelou and the capital building of Abila.</Added>']}, {'text': 'The citizens collected to hope that their voices would be heard by their chosen civil employees.', 'score': 0.8991080520219418, 'diff': ['<Added>The citizens collected to hope that their voices would be heard by their chosen civil employees.</Added>']}, {'text': 'They distributed the information on the printed aviators and donated by local businesses on the incongruencias of the form of life between the chosen civil employees of today and he does of some years.', 'score': 0.8912681379461497, 'diff': ['<Added>They distributed the information on the printed aviators and donated by local businesses on the incongruencias of the form of life between the chosen civil employees of today and he does of some years.</Added>']}, {'text': 'The demonstrators maintained the posters of martyrs of POK and sang for the social and economic parity, whereas the members black-had with the police of Abila formed lines faceless of the protectors, the command batons and the lateral arms surrounding to the crowds.', 'score': 0.8667746613551007, 'diff': ['<Added>The demonstrators maintained the posters of martyrs of POK and sang for the social and economic parity, whereas the members black-had with the police of Abila formed lines faceless of the protectors, the command batons and the lateral arms surrounding to the crowds.</Added>']}, {'text': 'On each one the mind was the question:', 'score': 0.84558093445295, 'diff': ['On <Changed>each</Changed> one the mind was the question:']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': ['<Added></Added>']}, {'text': '', 'score': 0, 'diff': []}, {'text': 'Who brings a weapon to a Pacific feels inside?', 'score': 0.5584700390999311, 'diff': ['<Added>Who brings a weapon to a Pacific feels inside?</Added>']}, {'text': 'The meeting had been published like pacific meeting of citizens to bring its preoccupations to the public sense.', 'score': 0.5073916230724659, 'diff': ['<Added>The meeting had been published like pacific meeting of citizens to bring its preoccupations to the public sense.</Added>']}, {'text': 'The most dangerous article of its hands was a picture dead girl sweet-faced of ten years of old - a Julian Vann that died in 1998 of the cancer caused by the benzene in its potable water.', 'score': 0.9633247786592286, 'diff': ['<Added>The most dangerous article of its hands was a picture dead girl sweet-faced of ten years of old - a Julian Vann that died in 1998 of the cancer caused by the benzene in its potable water.</Added>']}, {'text': '', 'score': 0, 'diff': []}, {'text': 'So that the government of Kronos felt the necessity to send to police squadron of the gross one?', 'score': 0.5836969754731095, 'diff': ['<Added>So that the government of Kronos felt the necessity to send to police squadron of the gross one?</Added>']}, {'text': 'The aviators who brought messages of the truth and justice were lazy in banks of the park, cafes and slight posts.', 'score': 0, 'diff': ['<Added>The aviators who brought messages of the truth and justice were lazy in banks of the park, cafes and slight posts.</Added>']}]]
        for i in range(0, len(aligns[0])):
            benchmark = [aligns[0][i]["text"]]
            for j in range(1, len(aligns)):
                text1_diff, text2_diff = find_diff(benchmark, [aligns[j][i]["text"]])
                if j == 1:
                    aligns[0][i]["diff"] = text1_diff[0]
                aligns[j][i]["diff"] = text2_diff[0]
    except Exception as e:
        print(e)
    else:
        return jsonify(aligns)

@app.route('/data/get_diff', methods=['GET'])
def get_diff():
    try:
        text1 = request.args.get('text1')  # request.args 是全部参数的字典
        text2 = request.args.get('text2')  # request.args 是全部参数的字典
        text1_diff, text2_diff = find_diff(cut_sentences(text1), cut_sentences(text2))
        diff = {"text1_diff": text1_diff, "text2_diff": text2_diff}
    except Exception as e:
        print(e)
    else:
        return jsonify(diff)

def get_align_in_cluster():
    file_path = os.path.join(basedir, 'all_news.csv')
    data_csv = pd.read_csv(file_path)
    news_dict = {}
    diff_result = {}
    for index, row in data_csv.iterrows():
        news_dict[row["ID"]] =  row["CONTEXT"]
    
    file_path = os.path.join(basedir, 'cluster_with_content_manual.json')
    with open(file_path, 'r',encoding='utf-8') as cluster_with_content_manual:
        clusters = json.loads(cluster_with_content_manual.read())
    isChange = False
    for index in clusters:
        cluster = clusters[index]
        print(index)
        for i in range(0, len(cluster)):
           for j in range(i + 1, len(cluster)):
                name0 = list(cluster[i].keys())[0]
                name1 = list(cluster[j].keys())[0]
                text1 = cut_sentences(news_dict[name0])
                text2 = cut_sentences(news_dict[name1])
                if len(text1) < len(text2):
                    isChange = True
                    text1_align, text2_align, adjust_record = two_text_align(text2, text1)
                else:
                    isChange = False
                    text1_align, text2_align, adjust_record = two_text_align(text1, text2)
                for k in range(0, len(text1_align)):
                    benchmark = [text1_align[k]["text"]]
                    text1_diff, text2_diff = find_diff(benchmark, [text2_align[k]["text"]])
                    text1_align[k]["diff"] = text1_diff[0]
                    text2_align[k]["diff"] = text2_diff[0]
                edge = name0 + "_to_"+ name1
                diff_result[edge] = text2_align if isChange == False else text1_align
                edge = name1 + "_to_"+ name0
                diff_result[edge] = text1_align if isChange == False else text2_align
    with open('diff_result.json', 'w', encoding='utf-8') as f:
        json.dump(diff_result, f,ensure_ascii=False,indent = 4)

# 如果使用需要先根据 get_align_in_cluster 修改
def get_align_all():
    file_path = os.path.join(basedir, 'all_news.csv')
    data_csv = pd.read_csv(file_path)
    news_dict = {}
    diff_result = {}
    for index, row in data_csv.iterrows():
        news_dict[row["ID"]] =  row["CONTEXT"]
    cnt = 0
    for i in news_dict:
        for j in news_dict:
            if i == j:
                continue
            print(cnt)
            cnt +=1
            text1 = cut_sentences(news_dict[i])
            text2 = cut_sentences(news_dict[j])
            text1_align, text2_align, adjust_record = two_text_align(text1, text2)

            for k in range(0, len(text1_align)):
                benchmark = [text1_align[k]["text"]]
                text1_diff, text2_diff = find_diff(benchmark, [text2_align[k]["text"]])
                text2_align[k]["diff"] = text2_diff[0]
            diff_result[i + "_to_"+ j] = text2_align
    with open('diff_result.json', 'w', encoding='utf-8') as f:
        json.dump(diff_result, f,ensure_ascii=False,indent = 4)

def find_missed_cluster():
    file_path = os.path.join(basedir, 'all_news.csv')
    data_csv = pd.read_csv(file_path)
    news_dict = {}
    exist_news = []
    missed_news = []

    for index, row in data_csv.iterrows():
        news_dict[row["ID"]] =  row["CONTEXT"]

    file_path = os.path.join(basedir, 'cluster_with_content_manual.json')
    with open(file_path, 'r',encoding='utf-8') as cluster_with_content_manual:
        clusters = json.loads(cluster_with_content_manual.read())
    for index in clusters:
        cluster = clusters[index]
        for i in range(0, len(cluster)):
            name0 = list(cluster[i].keys())[0]
            if name0 in exist_news:
                print(name0)
            else:
                exist_news.append(name0)
    cnt = 0
    for i in news_dict:
        if (i not in exist_news):
            missed_news.append(i)
    # missed_news = sorted(list(map(lambda x: news_dict[x], missed_news)), key = lambda x:x, reverse=True)
    missed_news = sorted(missed_news, key = lambda x:news_dict[x], reverse=True)
    for i in range (0,len(missed_news)):
        id = missed_news[i]
        print(json.dumps({
                id: {
                "content": news_dict[id].strip()
            }
        }))
    # print(len(missed_news))
    # print(missed_news)


    # for index in clusters:
    #     print(index)
    #     cluster = clusters[index]
    #     name0 = list(cluster[0].keys())[0]
    #     news0 = news_dict[name0]
    #     name00 = list(cluster[1].keys())[0]
    #     news00 = news_dict[name00]
    #     # cut_news0 = cut_sentences(news0)
    #     queries = [news0]
    #     query_embeddings = embedder.encode(queries)
    #     corpus = []
    #     corpus_name = []
    #     for j in missed_news:
    #         name1 = j
    #         news1 = news_dict[name1]
    #         corpus.append(news1)
    #         corpus_name.append(name1)
    #     corpus_embeddings = embedder.encode(corpus)
    #     for query, query_embedding in zip(queries, query_embeddings):
    #         distances = scipy.spatial.distance.cdist([query_embedding], corpus_embeddings, "cosine")[0]
    #         results = zip(range(len(distances)), distances)
    #         results = sorted(results, key=lambda x: x[1])
    #         print("\n\n======================\n\n")
    #         for idx, distance in results[0:5]:
    #             if 1-distance > 0.85:
    #                 print(json.dumps({
    #                         corpus_name[idx]: {
    #                         "content": corpus[idx].strip()
    #                     }
    #                 }))

if __name__ == '__main__':
    get_align_in_cluster()
    # find_missed_cluster()
    # app.run(host='0.0.0.0', port=8568, debug=True) #端口占用：netstat -aon|findstr "8888"     taskkill /pid  8568 /F   net stop mysql    net start mysql

    # text1 = "A long tense day of conflicting reports and confusing information has come to an end. What we know for certain is that 14 GAStech employees are not only missing, but kidnapped as confirmed by a Kronos Government source. At this time it is unclear who the missing are and whether they are citizens of Kronos of Tethys, as many GAStech employees are Tethan. There is still speculation regarding who was taken in the kidnapping and whether GAStech President and CEO Sten Sanjorge Jr. was the target, given that GAStech International has yet to make a statement to the press. Speculation about the motives of the kidnappers has been rampant due to the recent news of the GAStech Initial Public Offering only a month ago. At this time no one has claimed responsibility for the kidnapping. Edvard Vann, a GAStech - Kronos security guard who was interrogated and released after 6 hours, gave the indication that the Protectors of Kronos were involved or at least suspected as being the perpetrators behind today's events. A GAStech International senior security executive has been on site to support the investigation aiding the Abila Police Department and Kronos Government officials. January 20th was GAStech's annual corporate meeting with a Kronos Government reception to follow. Shortly after the morning meeting ended at 10:00, Abila Fire Department trucks responded to reports of a fire at the GAStech office. "
    # text2 = " A long tense day of conflicting reports and confusing information has come to an end. What we know for certain is that 14 GAStech employees are not only missing, but kidnapped as confirmed by a Kronos Government source. Edvard Vann, a GAStech - Kronos security guard who was interrogated and released after 6 hours, gave the indication that the Protectors of Kronos were involved or at least suspected as being the perpetrators behind today's events.  "
    # text1 = cut_sentences(text1)
    # text2 = cut_sentences(text2)
    # text1_align, text2_align, adjust_record = two_text_align(text1, text2)
    # for k in range(0, len(text1_align)):
    #     benchmark = [text1_align[k]["text"]]
    #     text1_diff, text2_diff = find_diff(benchmark, [text2_align[k]["text"]])
    #     text1_align[k]["diff"] = text1_diff[0]
    #     text2_align[k]["diff"] = text2_diff[0]
    # print(text1_align)
    # print(text2_align)
    # text3 = "Yesterday, because they have each 19 of June by last the three years of those in favor of the reunited protectors of Kronos demanding much just as they are in the last fourteen years old:  a end to the corruption of the officials of the government of Kronos and the cleaning of the toxic sweepings unloads that it has become the river of Tiskele near Elodis. The meeting that happened in several places through the city, including in front of publically-had home of president Kapelou and the capital building of Abila.  The citizens collected to hope that their voices would be heard by their chosen civil employees. They distributed the information on the printed aviators and donated by local businesses on the incongruencias of the form of life between the chosen civil employees of today and he does of some years. The demonstrators maintained the posters of martyrs of POK and sang for the social and economic parity, whereas the members black-had with the police of Abila formed lines faceless of the protectors, the command batons and the lateral arms surrounding to the crowds. On each one the mind was the question:   Who brings a weapon to a Pacific feels inside?  The meeting had been published like pacific meeting of citizens to bring its preoccupations to the public sense.  The most dangerous article of its hands was a picture dead girl sweet-faced of ten years of old - a Julian Vann that died in 1998 of the cancer caused by the benzene in its potable water. So that the government of Kronos felt the necessity to send to police squadron of the gross one? In spite of these severe efforts, as the people groups slid through the barricades and they moved through the streets to bring his message to the citizens of Kronos.  The aviators who brought messages of the truth and justice were lazy in banks of the park, cafes and slight posts. How can these civil employees - hypothetical obtaining close in pays public - be allowed the second the great homes, boats and the automobiles of luxury that boast of? "
    # text4 = "Yesterday, as they have each June 19th for the past three years supporters of Protectors of Kronos rallied demanding much the same as they have in the past fourteen years:  an end to the corruption of the Kronos government officials and the cleanup of the toxic waste dump that has become the Tiskele River near Elodis. The rally which took place at several venues across the city, including in front of President Kapelou's publically-owned home and in front of the Abila capital building.  The citizens gathered hoping their voices would be heard by their elected officials. They handed out information on flyers printed and donated by local businesses about the lifestyle incongruities between today's elected officials and those of a few years ago. Demonstrators held posters of POK martyrs and chanted for social and economic parity, while black-clad members of the Abila Police formed faceless lines of shields, batons and side arms surrounding the crowds. On everyone's mind was the question:  Who brings a gun to a peaceful sit in?  The rally had been publicized as a peaceful gathering of citizens to bring their concerns to the public consciousness.  The most dangerous item in their hands was a picture of a sweet-faced ten year dead old girl - Juliana Vann who died in 1998 of cancer caused by the benzene in her drinking water. Why did the Kronos government feel the need to send a police brute squad? Despite these heavy-handed efforts, as groups of people slipped through the barricades and moved through the streets to bring their message to the citizens of Kronos.  Flyers bringing messages of truth and justice were left on park benches, in coffee houses and on light poles. How can these officials - hypothetically getting by on public salaries - afford the second homes, large boats and luxury automobiles they flaunt? "
    # text5 = 'This article is the second installation of a series of three parts that deals with the problem every greater time an anguish of the community, the criminal fact of the government, and the alarming influence of multinational corporations in the country of Kronos. I took for above with Henk Bodrogi in the city that made purchases in the warehouse of the hardware of Ferro to repair an broken tractor.  Bodrogi has cultivated the soybeans its whole life, like its father and his parents. I asked to him about its life in the farm. "We have worked the Earth during long time - perhaps 200 years, perhaps a small piece more," Henk Bodrogi said to me as it chose on a package of per to us, looking for the right size.  "On the years we have added some hectares here and there.  To us it maintains occupied." Occupied it is an underestimation, as I found when I punctured to farmer wiry to say to me more. "My wife obtains the raising of children and title to teach, then she will do a little something so that we eat for the lunch and we work next to me until supper.  When the children get school caretakers make their tasks, and we are all in the house most of the times by darkness." "We do this most of the days," he we added, "with the exception of days of the adoration." "All we know one another one here," Bodrogi we explained whereas we go away. "Most of the families they have lived here for the generations.  The first new people who came to the city were with that company of the gas that constructed the back part of some years." I request Bodrogi if the business has been good. "We made quite good recently until time.  The benefits were good and added cultivated area, or increased the equipment.  Then we began to have all this hardship with the harvests." How, I it requested. "The harvests are not producing as they have in the past.  It awhile took the figure towards, outside then one of the calculated officials of the city towards outside calling in a specialist of the water.  They proved when it they said that the water was contaminated." Bodrodgi sighed, and with a glance surrounded in its eye thanked for he me by my interest and this it had to me to direct it the back home.I th anked for it I watched and to raise it in its car and head outside city. The specialist of the water turned out to be the international agency "health for all", an international agency with a mission to bring the healthy water to the communities caused sorrow by natural disasters, sketch and - coincidently - oil and development of the gas. I took for above with a representative of the health for all the following day.  Joclyn Reynolds is coordinating of the project for the "health for all".  She spoke to me on a call based on the satellites of her office of the field in Asia South-Eastern where she was efforts of the relevation of the creation which followed an earthquake. Ms Reynolds decided to speak me by some minutes between the meetings on its work in Elodis. "A civil employee of the city on a problem we made contact with enemy whereupon they had with its local water.  In years of last agriculture one had collapsed, and the incidence of certain diseases and defects of birth had risen.  The potable water of Elodis comes from the river of Tiskele, like all the water to cultivate, so we looked for a source against the current.  We above find sources of the useless disposition of the production in <km> of the operation of GAStech by waters.  The tests demonstrated to stops levels of the benzene, the tolueno, arsenic of xylene, the lead and the selenium, among other toxins. " "These substances Can happen naturally" I asked to him. "Not in these amounts, and not this one suddenly.  The contamination of the underground water is generally the result of the human activity.  The pipes of GAStech are sending the polluting agents in a pool.  The toxins are forming plume subsurface that leaks in the river of Tiskele of which the residents of the drainage of Elodis its potable water and irrigation for the harvests." "You spoke with GAStech on this?" "Oh yes," she answered.  "We thought at the outset that we gained the traction.  We solved several times with the representatives of GAStech, including one of "the senior" executives, Fluss hank.  It assured personally to us that GAStech would act responsible to provide material and financial aid towards efforts of the cleaning.  After a time, although, got to be clear that whereas Mr. Fluss was serious it was Sanjorge that makes the decisions.  It is evident that it [Sanjorge] does not have any interest in the well-being of the residents of Elodis, or the atmosphere." Sten Sanjorge, the Jr, who had inherited his part in the company of his father in 1990, had developed a reputation for the practices of business of cutthroat. "When we did not make progress with GAStech," Reynolds continued, "the leaders of the community decided to approach the government of Kronos for the aid.   By our policy - and with the permission of the leaders of Elodis - we published the test results in an official public document.  The leaders of then Elodis approached the officials of the government like citizens of a community of Kronesian armed with the scientific analysis.  To our he assured them agency that we would be again available to help anyway when those agreements were concluded. " To this point the Reynolds far from the telephone called ms, so I returned to my friend of the editor, Pondo Reese to tell to end history. Part three will be published the 15 of May of 1998 '
    # r = cut_sentences1(text5)
    # for i in r:
    #     print(i)
    # print(get_align({'1': text1,'2': text2, '3': text3, '4': text4 }))
    # diff = find_diff([''], ['222'])
    # print(diff)
    # text4 = "Yesterday, since they have collected each 19 June for the past three years defenders of guards of Kronos much requiring same if they have in the past the fourteen years:  an end to the corruption of the Kronos government civil servants and the cleaning turn of the toxic afvalstortplaats which the river Tiskele has become near Elodis. The collection which took place at different venues concerning the city, which for publicly-owned include the house of president Kapelou's and for the head bldg. Abila.  The citizens collected hoping their votes by their preferred civil servants are heard. They distributed information on aviators who by local ventures over the life style absurd present between the preferred civil servants of today and which of a couple year is pressed and is given suffered. Posters loved the demonstration systems martyrs POK and chanted for social and economic parity, whereas black-clad the members of the police force Abila anonymous lines of shields formed, batons and they weapons which surround the mob. On everyone the opinion the question was:  WHO brings a gun to peacefully present is?  The collection make had been confessed as itself peaceful collecting citizens their bring care to the public conscience.  The most dangerous point in their hands a picture of little girl of ten years - Juliana Vann which died in 1998, of cancer which is caused by the benzene in its drinking water. Why did the government feel Kronos the need a police force brutal send plow? In spite of these awkward efforts, as groups of people of who by barricades has slipped and which are moved by the streets to bring their reported to the citizens of Kronos.  The aviators who report of truth and justice to bring became to leave on park banks, in coffee houses and on light Poland. How can these civil servants can those - hypothetical become on public salaries - second houses, the large boats and the luxury autos they flaunt permit themselves? "
    
    # text5 = "Yesterday, because they have each 19 of June by last the three years of those in favor of the reunited protectors of Kronos demanding much just as they are in the last fourteen years old:  a end to the corruption of the officials of the government of Kronos and the cleaning of the toxic sweepings unloads that it has become the river of Tiskele near Elodis. The meeting that happened in several places through the city, including in front of publically-had home of president Kapelou and the capital building of Abila.  The citizens collected to hope that their voices would be heard by their chosen civil employees. They distributed the information on the printed aviators and donated by local businesses on the incongruencias of the form of life between the chosen civil employees of today and he does of some years. The demonstrators maintained the posters of martyrs of POK and sang for the social and economic parity, whereas the members black-had with the police of Abila formed lines faceless of the protectors, the command batons and the lateral arms surrounding to the crowds. On each one the mind was the question:   Who brings a weapon to a Pacific feels inside?  The meeting had been published like pacific meeting of citizens to bring its preoccupations to the public sense.  The most dangerous article of its hands was a picture dead girl sweet-faced of ten years of old - a Julian Vann that died in 1998 of the cancer caused by the benzene in its potable water. So that the government of Kronos felt the necessity to send to police squadron of the gross one? In spite of these severe efforts, as the people groups slid through the barricades and they moved through the streets to bring his message to the citizens of Kronos.  The aviators who brought messages of the truth and justice were lazy in banks of the park, cafes and slight posts. How can these civil employees - hypothetical obtaining close in pays public - be allowed the second the great homes, boats and the automobiles of luxury that boast of? "
    #
    # text6 = "Yesterday, because they more or less even have each June 19 during the three last years of defenders of the guards of Kronos gathered requiring as they have in fourteen last years:  an end with the corruption of the civils servant of government of Kronos and the cleaning of the toxic loss empty which became the river of Tiskele close to Elodis. The gathering which took place with several place of appointment through the city, including in front of the publically-had house of the President Kapelou and in front of the capital building of Abila.  The citizens collected to hope that their voices would be heard by their elected civils servant. They distribueré information on insects printed and given by local companies about incongruities of life style between the civils servant elected of today and those few years ago. The demonstrators held of the posters of martyrdoms of POK and sang for the social and economic parity, whereas the black-plated members of the police force of Abila formed the lines without face of the shields, the sticks and the side arms surrounding crowd. On each one the spirit was the question:  Who brings a gun to peaceful rests inside?  The gathering had been given publicity like peaceful meeting of the citizens to bring their concern to the public conscience.  The most dangerous article in their hands was an image of a dead maid ten years old nice - Juliana Vann which died in 1998 of the cancer caused by benzene in its drinking water. Why the government of Kronos did feel the need for sending the police force group of rough? In spite of these awkward efforts, as the groups of people slipped by the barricades and moved by the streets to bring their message to the citizens of Kronos.  Insects bringing of the messages of the truth and justice were left on the park puts except play, in coffees and on the light posts. How can these civils servant - hypothetically obtaining near on public wages - allow the second homes, the large boats and the cars of luxury which they post? "
    #
    # text7 = "With large fanfare international President and CEO Sten Sanjorge Jr. of GAStech, revealed the new emblem of the company, a part of the rebranding process of the company. During the press conference Sanjorge Jr. spoke of the new emblem - tri-part blue flame - which is of a booklet reminding position GAStech and is help products as a clean fuel alternative. He also provided with references that tri-part flame  represent the past, the present, and the future of the company in that by one eye on the past that to keep we have known of where we came - our records beginning; one eye on the future we will know where we - our coming success to go; and both feet which are planted in the present we in the ongoing changing, competitive industry. Finally Sanjorge, Jr. claimed international blue flame GAStech treaties land-mark of environment responsibility, and a symbol of clean energy matter are which moves itself ahead. This rebranding process and new emblem seem be for in reply to recent problem the multinational gas giant with in Kronos including 19 February protest at the headquarters of GAStech - of Kronos of 200 people has wrestled who blocked entrance to the bldg., resulting in different arrests. The protest and others in and around Abila, the capital of Kronos, have been in reply to the so-called questions of the water pollution and a lack of government and response GAStech. Sten Sanjorge, Jr. declined to give comment directly on questions concerning protests and environment pollution. He did deviate, today a large day for GAStech is. I the day by unfounded, libelous leave border has gone off the rails, statements. "
