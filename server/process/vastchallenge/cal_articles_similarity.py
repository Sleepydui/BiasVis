# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-03-21 10:55:42
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-03-21 11:49:55

import csv
from sentence_transformers import SentenceTransformer
import json

def clean_text(text):
  return text.strip()

def get_data(file, inputfolder):
  # "Date Headline  URL Hit Sentence  Source  Influencer  Country Sentiment Time  State City  Content"
  articles = []
  header = []
  with open(inputfolder + '/' + file + '.csv', "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    tmp = list(reader)
    header = tmp[0][:12]
    articles = tmp[1:]

  new_articles = []

  print(header)

  attributes = ['Date', 'Headline', 'URL', 'Content']
  for a in articles:
    b = []
    for attr in attributes:
      b.append(a[header.index(attr)])
    b[attributes.index('Content')] = clean_text(b[attributes.index('Content')])
    if b[attributes.index('Content')] != '':
      new_articles.append(b)

  return new_articles, attributes

def get_content_vector(content, model):
  return model.encode(content)

def get_embeddings(articles, header, model):
  for i, a in enumerate(articles):
    a.append(model.encode(a[header.index('Headline')]).tolist())
    a.append(get_content_vector(a[header.index('Content')], model).tolist())

    if i % 100 == 0:
      print(i)


  header.append('Headline_vector')
  header.append('Content_vector')

  return header



def main(file, inputfolder):
  articles, header = get_data(file, inputfolder)
  model = SentenceTransformer('all-MiniLM-L6-v2')

  header = get_embeddings(articles, header, model)

  with open(inputfolder + '/' + file + '.json', 'w', encoding='utf-8') as f:
    json.dump({'header': header, 'articles': articles}, f, ensure_ascii=False)




# file = "2020 United States presidential debates-Fox News"
# inputfolder = '/Users/wakouboy/Projects/VueProjects/Bias/server/data/debates'

file = "2021 United States Capitol attack-CNN"
inputfolder = './data/capitolattack'

if __name__ == '__main__':
  main(file, inputfolder)



# sentences = ['This framework generates embeddings for each input sentence. Sentences are passed as a list of string.',
#     'Sentences are passed as a list of string.', 
#     'The quick brown fox jumps over the lazy dog.']

#Sentences are encoded by calling model.encode()


#Print the embeddings
# for sentence, embedding in zip(sentences, sentence_embeddings):
#     print("Sentence:", sentence)
#     print("Embedding:", embedding)
#     print("")
