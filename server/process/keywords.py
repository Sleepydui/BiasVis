# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-06-28 22:48:18
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-04-03 23:06:56

import yake

import re
import string
from sentence_transformers import SentenceTransformer
from util import read_file, read_json
import numpy as np
import spacy

from nltk import word_tokenize, pos_tag
from nltk.corpus import wordnet
from nltk.stem import WordNetLemmatizer
from nltk.tag import StanfordNERTagger

from util import read_json, write_json

import jieba
import jieba.analyse
import jieba.posseg as pseg


entity2entity = read_json('./entity/entity.json')

nlp = spacy.load("en_core_web_sm")
nlpcn = spacy.load("zh_core_web_sm")

s1 = read_json('./stopwords/stopwords.json')
s2 = read_file('./stopwords/debate_stopwords')
stopwords = set(s1 + s2)



# with open('./keywords/cn_keywords.txt', 'r', encoding='utf-8') as f:
#   words = f.readlines()
#   for word in words:
#     word = word.split('\n')[0]
#     tags = word.split(' ')
#     jieba.add_word(tags[0], tags[1], tags[2])

  # jieba.load_userdict(f.read())
jieba.load_userdict('./keywords/cn_keywords.txt')

jieba.load_userdict('./keywords/cn_keywords_manul.txt')

# custom_kw_extractor = yake.KeywordExtractor(n = 2)

def get_wordnet_pos(tag):
    if tag.startswith('J'):
        return wordnet.ADJ
    elif tag.startswith('V'):
        return wordnet.VERB
    elif tag.startswith('N'):
        return wordnet.NOUN
    elif tag.startswith('R'):
        return wordnet.ADV
    else:
        return None

# 词性还原
def get_origianl_words(sentence):
  # sentence = 'football is a family of team sports that involve. to varying degrees. kicking a ball to score a goal.'
  tokens = word_tokenize(sentence)  # 分词
  tagged_sent = pos_tag(tokens)     # 获取单词词性
  wnl = WordNetLemmatizer()
  lemmas_sent = []
  for tag in tagged_sent:
    # wordnet_pos = get_wordnet_pos(tag[1]) or wordnet.NOUN
    # lemmas_sent.append(wnl.lemmatize(tag[0], pos = wordnet_pos)) 
    # 词形还原
    # 只要名词
    wordnet_pos = get_wordnet_pos(tag[1])
    if wordnet_pos == wordnet.NOUN:
      lemmas_sent.append(wnl.lemmatize(tag[0], pos = wordnet_pos))
  return lemmas_sent

def get_cn_words(sentence, entities, persons):
  seg_list = jieba.cut(sentence, cut_all=False)
  new_words = []
  entities = set([e[0] for e in entities])
  for word in seg_list:
    if len(word) < 2:
      continue
    if word[-1] == '市' or word[-1] == '县':
      continue
    if word in entities:
      continue
    if word in persons:
      continue
    new_words.append(word)
  return new_words


def splitSentencesIntoWords_cn(sentences):
  p_words = []
  for ssss in sentences: # 段落
    s_words = []
    for ss in ssss:
      seg_list = jieba.cut(ss, cut_all=False)
      s_words.append(list(seg_list))
    p_words.append(s_words)

  return p_words

def splitSentencesIntoWords(sentences):
  p_words = []
  for ssss in sentences: # 段落
    s_words = []
    for ss in ssss:
      seg_list = ss.split(' ')
      s_words.append(list(seg_list))
    p_words.append(s_words)

  return p_words



def extract2Keyowrds(text):
  keywords = custom_kw_extractor.extract_keywords(text)
  for kw in keywords:
    print(kw)



def getkeywordsFromText(text, keywords):
  all_words = re.sub('['+string.punctuation+']', '', text).split()
  words = []
  keywords = set(keywords)
  all_words = set(all_words)
  ### 词的频率怎么计算
  #一篇文章只算一次
  for word in all_words:
    word = word.lower()
    if word == 'taxes':
      word = 'tax'
    if word in keywords:
      if not word in words:
        words.append(word)
  return words

def getkeywordsFromTextByDict(id2info, news_array, keywords):
  for news in news_array:
    id2info[news[0]] = {'source': news[1], 'words': getkeywordsFromText(news[3], keywords)}

def getkeywordsFromTextByTFIDF(id2info, news_array, words_path):
  all_news_words = []
  for news in news_array:
    news[3] = remove_entity(news[3])
    # all_words = re.sub('['+string.punctuation+']', '', news[3]).split()
    all_words = get_origianl_words(news[3])
    clean_words = []
    for word in all_words:
      if len(word) < 3:
        continue
      if word in stopwords:
        continue
      clean_words.append(word)
    all_news_words.append(clean_words)

  keywords_list = TFIDF(all_news_words)

  for i in range(len(news_array)):
    news = news_array[i]
    id2info[news[0]] = {'source': news[1], 'words': keywords_list[i][:10]}

  write_json(id2info, words_path)


# 二维数组，文章，关键词
# https://zhuanlan.zhihu.com/p/97273457


from gensim import corpora
from gensim import models

def TFIDF(words_list):
  dic = corpora.Dictionary(words_list)
  corpus = [dic.doc2bow(words) for words in words_list]
  tfidf = models.TfidfModel(corpus)
  corpus_tfidf = tfidf[corpus]
  new_words = []
  for corpus in corpus_tfidf:
    sorted_corpus = sorted(list(corpus), key=lambda x: x[1], reverse=True)
    top_words = [dic[a[0]] for a in sorted_corpus]
    new_words.append(top_words)

  return new_words



def remove_entity(text):
  doc = nlp(text)
  text = text.lower()
  for ent in doc.ents:
    entity = ent.text.lower()
    text = text.replace(entity, '')

  return text

def remove_entity_cn(text):
  doc = nlpcn(text)
  text = text.lower()
  for ent in doc.ents:
    entity = ent.text.lower()
    text = text.replace(entity, '')

  return text







def extractKeyowrdsWithoutEntity(text, stopwords, stopwords2):
  # nlp = spacy.load("en_core_web_sm")
  doc = nlp(text)
  text = text.lower()
  for ent in doc.ents:
    entity = ent.text.lower()
    text = text.replace(entity, '')

  # print(text)


  all_words = re.sub('['+string.punctuation+']', '', text).split()
  clean_words = []
  for word in all_words:
      word = word.lower()
      if word in stopwords or word in stopwords2:
          continue
      clean_words.append(word)
  return clean_words

# def entity_recognition(text):
#     nlp = spacy.load("en_core_web_sm")
#     doc = nlp(text)
#     for ent in doc.ents:
#       entity = ent.text.lower()
#       tp = ent.label_
#       print(entity, tp)


def aggregate_keywords(words):
    word_dict = {}

    for word in words:
        if not (word in word_dict):
            word_dict[word] = 0
        word_dict[word] += 1

    words_num_array = []

    for word in word_dict:
        words_num_array.append([word, word_dict[word]])

    words_num_array = sorted(words_num_array, key=lambda x: x[1], reverse=True)

    return words_num_array

def words_fre_cal(words_info):
    words_array = []
    for word in words_info:
        words_array.append([word, words_info[word][0], words_info[word][1]])

    words_array = sorted(words_array, key=lambda x: (x[1] + x[2]), reverse=True)

    # words_array = words_array[0: 30]
    # print(word_items)

    return words_array
    
def cal_keywords(tree, id2info, source1, source2):
    def goTree(node):
        words_info = {}
        for i in range(len(node['articles'])):
            _words = id2info[str(node['articles'][i])]['words']
            _source = id2info[str(node['articles'][i])]['source']
            for _word in _words:
                if not _word in words_info:
                    words_info[_word] = [0, 0]
                if _source == source1:
                    words_info[_word][0] += 1
                else:
                    words_info[_word][1] += 1
        node['words'] = words_fre_cal(words_info)
        if 'children' in node:
            for child in node['children']:
                goTree(child)
    goTree(tree)



   
def entity_recognition(text):
    # nlp = spacy.load("en_core_web_sm")
    doc = nlp(text)
    entities = {}
    for ent in doc.ents:
      entity = ent.text.lower()
      type = ent.label_
      if entity in entity2entity:
        entity = entity2entity[entity]
      if entity == 'covid':
        type = 'NORP'
      if entity == 'kazakh':
        kazakh = 'GPE'
      if type in ['PERSON', 'NORP', 'ORG', 'GPE', 'LOC']:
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
    # 输出的entity，是最可能的type
    return entities


def entity_recognition_cn(text):
  doc = nlpcn(text)
  entities = {}
  for ent in doc.ents:
    entity = ent.text.lower()
    type = ent.label_
    if entity[-1] == '市' or entity[-1] == '县' or entity[-1] == '区':
      entity = entity[0:-1]
    if entity in entity2entity:
      entity = entity2entity[entity]
    if entity == 'covid':
      type = 'GPE'
    if entity == '图' or entity == '坦言':
      continue
    if entity == '嘉义' or entity == '台湾' or entity == '台北' or entity == '新竹' or entity == '日本' or entity == '中国':
      type = 'GPE'
    if entity == '韩国瑜':
      type = 'PERSON'
    if entity == '中央社' or entity == '蓝绿':
      type = 'ORG'
    if type in ['PERSON', 'NORP', 'ORG', 'GPE', 'LOC']:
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
  # 输出的entity，是最可能的type
  # for i in range(len(entities)):
  #   entities[i] = list(entities[i])
  #   if entities[i][0][-1] == '市' or entities[i][0][-1] == '县':
  #     entities[i][0] = entities[i][0][0:-1]
  return entities

def split_words_from_text(text, stopwords, stopwords2):
    all_words = re.sub('['+string.punctuation+']', '', text).split()
    clean_words = []
    for word in all_words:
        word = word.lower()
        if word in stopwords or word in clean_words:
            continue
        clean_words.append(word)
    return clean_words


def splitTextSegements(text):
  raw_paragraphs = text.split('\n')
  paragraphs = []
  for p in raw_paragraphs:
    p = p.strip()
    if p!='':
      paragraphs.append(p)

  text_segments = []
  for p in paragraphs:
    segments = []
    doc = nlp(p)
    entity_label_pairs = []
    for ent in doc.ents:
      entity_label_pairs.append([ent.text, ent.label_])

    text = p

    for pair in entity_label_pairs:
      e = pair[0]
      label = pair[1]

      pre_text, after_text = text.split(e, 1)

      pre_text = pre_text.strip()
      after_text = after_text.strip()

      if pre_text!= '':
        segments.append([pre_text, 'text'])

      segments.append([e, label])

      text = after_text

    if text != '':
      segments.append([text, 'text'])

    text_segments.append(segments)
  return text_segments



def splitTextSegementsSentence(text):
  raw_paragraphs = text.split('\n')
  paragraphs = []
  for p in raw_paragraphs:
    p = p.strip()
    if p!='':
      # ss = p.split('.')
      ss = [i.text for i in nlp(p).sents]
      sa = []
      for s in ss:
        s = s.strip()
        if s!= '':
          sa.append(s)
      if len(sa) > 0:
        paragraphs.append(sa)

  text_segments = []
  for paragraph in paragraphs:
    p_segments = []
    for sentence in paragraph:
      s_segments = []
      doc = nlp(sentence)
      entity_label_pairs = []
      for ent in doc.ents:
        entity_label_pairs.append([ent.text, ent.label_])

      text = sentence

      for pair in entity_label_pairs:
        e = pair[0]
        label = pair[1]

        pre_text, after_text = text.split(e, 1)
        # 这样split，会把一些词，如coronvirus, us去掉...
        

        pre_text = pre_text.strip()
        after_text = after_text.strip()

        if pre_text!= '':
          s_segments.append([pre_text, 'text'])

        s_segments.append([e, label])

        text = after_text
      # print(text)
      if text != '':
        s_segments.append([text, 'text'])

      p_segments.append(s_segments)

    text_segments.append(p_segments)

  # print(text_segments)

  # for s in text_segments:
  #   print(s)
  #   print('\n')
  return text_segments

 


def splitTextIntoSentences(text):
  paragraphs = text.split('\n')
  sentences = []
  for p in paragraphs:
    p = p.strip()
    if p!='':
      ss = [i.text for i in nlp(p).sents]
      sentences.append(ss)

  return sentences


def splitTextIntoSentences_cn(text):
  paragraphs = text.split('\n')
  sentences = []
  for p in paragraphs:
    p = p.strip()
    if p!='':
      ss = [i.text for i in nlpcn(p).sents]
      sentences.append(ss)

  return sentences










def getContentVecotr(model, text):
  paragraphs = text.split('\n')
  vectors = []
  for p in paragraphs:
    p = p.strip()
    if p!= '':
      t_p = np.array(model.encode(p).tolist())
      # print(t_p[0])
      vectors.append(t_p)

  t_v = np.zeros(len(t_p))

  for v in vectors:
    t_v = t_v + v

  # print(t_v[0])

  return t_v / len(vectors)





if __name__ == '__main__':
  # text = "Tonight is the first of three scheduled presidential debates , \n and it's shaping up to be a historic political donnybrook. President Donald Trump and former Vice President Joe Biden will take the stage at 9 p.m. at Case Western Reserve University and Cleveland Clinic. Fox News' Chris Wallace will moderate, and he's released a list of six general topics: the candidates' records, the Supreme Court, Covid-19, the economy, race and violence, and election integrity. Of course, things may change as the debate goes along. For instance, Trump may need to answer to the recent bombshell news about his tax returns, as well as focus on earlier revelations about his handling of the pandemic"
  # # text = "Tonight is the first of three scheduled presidential debates."
  # # extract2Keyowrds(text)
  # # splitTextSegementsSentence(text)
  # # splitTextIntoSentences(text)
  # text = "林智坚的论文案被列入民进党败选检讨报告，他28日晚间也发表致歉声明。（图／记者屠惠刚摄）\n\n记者江采蓁／综合报导\n\n民进党2022九合一大选败选，检讨小组召集人郑文灿28日公布检讨报告内容，黑金及重大治安争议、新竹市前市长林智坚论文事件、提名机制都入列，被提及到的林智坚也于脸书发表声明"
  # model = SentenceTransformer('all-MiniLM-L6-v2')
  # print(getContentVecotr(model, text))
  # print(get_origianl_words('dealing'))
  # # print(extractKeyowrdsWithoutEntity(text))
  # stopwords = read_json('./stopwords/stopwords.json')
  # stopwords2 = read_file('./stopwords/debate_stopwords')
  # print(len(stopwords), len(stopwords2))
  # 
  sss = [["朱立伦在吃饭的时候指出，今年台南市议会，民进党28席，国民党15席，原本就知道国民党没有当选议长的可能，他提到，不过，选不上议长，与内定的「副议长参选人」竟带枪投靠、直接跑票，出人意外的程度，还是有很大的差别。", "他表示，选前民进党六位正国会议员，被怀疑可能跑票，没想到正式选议长时票票入匦，反倒是三名国民党台南市议员阵前倒戈，前一天媒体才刚报导「郭信良＋李文俊可望过关」，隔一天国民党前副议长李文俊本人就直接票投民进党议长参选人邱莉莉，猪羊变色。"]]

  print(splitSentencesIntoWords(sss))
  # print(entity_recognition_cn(text))
  # print(get_cn_words(text, ['林智坚', 'PERSON']))
  a = read_file("./keywords/cn_keywords.txt")

  # print(a)
