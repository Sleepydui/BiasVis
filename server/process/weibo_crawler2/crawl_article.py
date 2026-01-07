# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2023-03-31 15:52:48
# @Last Modified by:   wakouboy
# @Last Modified time: 2023-03-31 17:49:09


import csv
import os
import random
import re
import sys
import traceback
from datetime import datetime, timedelta
from time import sleep
import pandas as pd
from lxml import etree
import requests

from newspaper import Article

headers = {
    # 'authority': 'weibo.com',
    'sec-ch-ua': '"Google Chrome";v="111", "Not(A:Brand";v="8", "Chromium";v="111"',
    'sec-ch-ua-mobile': '?0',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36',
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-site': 'none',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-dest': 'document',
    'accept-language': 'en,en-US;q=0.9',
    'cookie': 'SINAGLOBAL=1898148141805.276.1665728233053; ariaReadtype=1; ariaMouseten=null; ariaStatus=false; UOR=,,m.weibo.cn; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W52RrXUDmguX9ziQ3WqVIvK5JpX5KMhUgL.Foz0So.p1Kq0eo22dJLoIERLxKqL1h.L12zLxKqL1-eLB.2LxKML1KBLBKnLxKqL1hnLBoMEe0q4eK.ce0zp; XSRF-TOKEN=_dAz-y7JcPTke9wrmB02wnkb; SSOLoginState=1680114342; _s_tentry=-; Apache=9206624155006.69.1680155115818; ULV=1680155115870:3:2:2:9206624155006.69.1680155115818:1679932028019; ALF=1682826408; SCF=ArzK-UP7GO2yRtl_53MrQ06D5i-I86sNrgMrptGRmGsdBKRnqqeoSuljdqqE6h3v1A1Qh4_f1K1dYJqTas5I23Q.; SUB=_2A25JIif5DeRhGeRN7VsQ-SjPyT2IHXVqVh4xrDV8PUNbmtAGLRHtkW9NU5xMaaGPXj4XW7amGl3D-grTnoYbKUIn; WBPSESS=oaqfGpuBr7-UtSFsCHFHSt5RxL-hYYU20puv2cqW1qVBK96zsIx7SS3-E5l8Mt_r1lEuTcNzeSc4UFH2pHvDAqw9nF50oWc48jOw6Num9bqgZzg8CABBxx-lYKN1hyMjt2anMIXMP-Nk3_0C6JX5rg=='
}


def getArticle(url):
  article = Article(url, language='zh')
  article.download()
  article.parse()
  # print(article.text)
  return article.title, article.text

def parseDetail(detail_url):
    response = requests.get(url= detail_url, headers= headers, timeout=10)

    html = etree.HTML(response.text)

    ps = html.xpath('//p')

    title = html.xpath('//*[@id="plc_main"]/div/div/div/div[2]/div[1]')[0].xpath('./text()')[0]
    # print(title)

    all_text = []

    for p in ps:
        # img = p.xpath('.//img/@src')
        # if img:
        #     all_text.append(img[0])
        text = p.xpath('.//text()')
        if text and len(text[0]) > 0:
            all_text.append(text[0])

    all_text = '\n'.join(all_text)

    # print(all_text)

    return title, all_text

def getArticleUrl(mid):
  response = requests.get('https://weibo.com/ajax/statuses/show?id=' + mid, headers = headers, timeout = 10).json()
  if 'url_struct' in response and response['source'] != '微博视频号': # 不是视频
    print(response['source'])
    print(response['url_struct'][0]['long_url'])
    return response['url_struct'][0]['long_url']
  return None


def getArticles(file, articles, keys):
  df = pd.read_csv('./user/' + file)
  for index, row in df.iterrows():
    # print('')
    if index % random.randint(6, 10) == 0:
      sleep(random.randint(1, 3))
    try:
      print(row['wid'])
      url = getArticleUrl(row['wid'])
      # print(url)
      if url != None:
        article = []
        title = ''
        content = ''
        if 'weibo' in url:
          title, content = parseDetail(url)
        else:
          title, content = getArticle(url)
       
        for key in keys:
          article.append(row[key])

        article.append(title)
        article.append(content)
        article.append(url)
        
        articles.append(article)

        print('index - number:', index,len(articles))
    except Exception as e:
      print('Error: ', e)
      traceback.print_exc()


def writeCSV(file, keys, articles):
  with open('./article/' + file, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerows([keys])
    writer.writerows(articles)

if __name__ == '__main__':
  file = "新京报.csv"
  articels = []
  if os.path.exists('./article/' + file):
    print('已有文件存在')
  else:
    keys = ['weibo_link', 'publish_time','like_num','forward_num','comment_num']
    getArticles(file, articels, keys)
    keys.append('title')
    keys.append('content')
    keys.append('url')
    writeCSV(file, keys, articels)


  # url = getArticleUrl('MqX4ob2ql', headers)
  # print(url)
  # parseDetail(url, headers)



