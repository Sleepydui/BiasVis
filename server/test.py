from gensim import corpora, models

import re
import string
# 创建文档列表
# documents = ["the house had a tiny little mouse",
#              "the cat saw the mouse",
#              "the mouse ran away from the house",
#              "the cat finally ate the mouse",
#              "the end of the mouse story"]


# def TFIDF(words_list):
#   dic = corpora.Dictionary(words_list)
#   corpus = [dic.doc2bow(words) for words in words_list]
#   tfidf = models.TfidfModel(corpus)
#   corpus_tfidf = tfidf[corpus]
#   new_words = []
#   for corpus in corpus_tfidf:
#     # sorted_corpus = sorted(list(corpus), key=lambda x: x[1], reverse=True)
#     top_words = [[dic[a[0]], a[1]] for a in corpus]
#     print(top_words)
#     new_words.append(top_words)

#   return new_words


# words_list = [re.sub('['+string.punctuation+']', '', doc).split() for doc in documents]
# print(words_list)

# print(TFIDF(words_list))
# 
# 
# 
from nltk import word_tokenize, pos_tag
from nltk.corpus import wordnet
from nltk.stem import WordNetLemmatizer

# 获取单词的词性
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


def get_origianl_words(sentence):
  sentence = 'bidens is a family of team sports that involve. to varying degrees. kicking a ball to score a goal.'
  tokens = word_tokenize(sentence)  # 分词
  tagged_sent = pos_tag(tokens)     # 获取单词词性
  wnl = WordNetLemmatizer()
  lemmas_sent = []
  for tag in tagged_sent:
    wordnet_pos = get_wordnet_pos(tag[1]) or wordnet.NOUN
    lemmas_sent.append(wnl.lemmatize(tag[0], pos=wordnet_pos)) # 词形还原
  return lemmas_sent
# print(get_origianl_words(''))



# import jieba.posseg as pseg
# words = pseg.cut("傳顧立雄有望接任閣揆　高嘉瑜讚「不錯人選」：表現可圈可點")
# # type(words) = <class 'generator'>

# for w in words:
#   print(w.word, w.flag)


import nltk
import ssl

try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

nltk.download()


# 创建词典
# dictionary = corpora.Dictionary(doc.lower().split() for doc in documents)

# # 将文档转换为词袋模型
# corpus = [dictionary.doc2bow(doc.lower().split()) for doc in documents]

# # 计算TF-IDF模型
# tfidf = models.TfidfModel(corpus)

# # 应用TF-IDF转换
# corpus_tfidf = tfidf[corpus]

# # 查看结果
# for corpus in corpus_tfidf:
#   sorted_corpus = sorted(list(corpus), key=lambda x: x[1], reverse=True)
#   # print(sorted_corpus)
#   words_fre = [[dictionary[a[0]], a[1]] for a in sorted_corpus]
#   print(words_fre)
