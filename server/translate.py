# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-02-08 11:06:24
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-02-11 16:04:25
import requests
import hashlib
import json
import csv

import time 


def translate_article(article):
  paragraphs = article.split('\n')

  ans_array = []

  for p in paragraphs:
    a = p.strip()
    # print(a)
    if a!= '':
      ans_array.append(get_translations(a))
    else:
      ans_array.append(p)

  return '\n'.join(ans_array)



def get_translations(text):
  time.sleep(2)
  url = "http://api.fanyi.baidu.com/api/trans/vip/translate?q=%s&from=auto&to=zh&appid=%s&salt=%s&sign=%s"
  appid = "20190330000282580"
  salt = '1435660288'
  key = 'rP9jI8f3_XF0d76tt4NY'
  sign = hashlib.md5(bytes(appid + text + salt + key, encoding="utf8")).hexdigest()
  res = json.loads(requests.get(url % (text, appid, salt, sign)).text)
  # print(res)
  return res['trans_result'][0]['dst']

filename = '哈萨克斯坦全境进入紧急状态_content.csv'

infile = open(filename, 'r') 
news_list = list(csv.reader(infile))
news_header = news_list[0]
content_index = news_header.index('爬取的新闻内容')
news_list = news_list[1:]

tranlsted_news_list = []

for index, news in enumerate(news_list):
  # print(index)
  # if index < 2000 or index > 2030:
  #   continue
  translated_text = ''
  try:
    content = news[content_index]
    if content.strip() == '':
      # continue
      translated_text = ''
    else:
      translated_text = translate_article(content)
    # print(translated_text)
  except Exception as e:
    print(e)

  news.append(translated_text)
  tranlsted_news_list.append(news)

  # print(url)
  # print(title)
  # print(text)
  print(index)
  # if index > 20:
  #   break


news_header.append('翻译后的新闻内容')


with open(filename.split('.csv')[0] + '_translated.csv', 'w', encoding='utf-8', newline='') as f:
  writer = csv.writer(f)
  writer.writerow(news_header)
  for content in tranlsted_news_list:
    try:
      writer.writerow(content)
    except Exception as e:
      print(e)
