# -*- coding: utf-8 -*-
import requests
import time
import random
import json
import tornado.ioloop
import tornado.web
import tornado.httpserver
import tornado.options
import os
import sys
from tornado.options import define, options
import tornado.websocket
import datetime

import numpy as np

# from sentence_transformers import SentenceTransformer, util
# model = SentenceTransformer('all-MiniLM-L6-v2')
model = ''

# sys.path.append("/Users/wakouboy/Projects/VueProjects/Bias/server/process/vastchallenge/")
# sys.path.append("./process/vastchallenge/")
sys.path.append("./process/")


# print(sys.path)

from data import *


# import frq_path_stat
define("port", default=22026, type=int, help = "run on the given port")

client_file_root_path = os.path.join(os.path.split(__file__)[0],'../')
client_file_root_path = os.path.abspath(client_file_root_path)


sentence_type = {}
data_name = ''
# global_articles = []

# id2segments = get_article_segments('debate')



class getCapitolDataHandler(tornado.web.RequestHandler):
    def post(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");
     

    def get(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS"); 
      print('...............checkClassNameHandler')
      params = self.get_argument('params')
      params = json.loads(params)
      w = params['w']
      w1 = params['w1']
      w2 = params['w2']
      data = get_data(w, w1,w2, 'capitol')
      self.write({'data': data})

class getDataHandler(tornado.web.RequestHandler):
    def post(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");
     

    def get(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS"); 
      print('...............checkClassNameHandler')
      try:
        params = self.get_argument('params')
        params = json.loads(params)
        global data_name
        data_name = params['data_name']

        # clustering = get_data(w, w1, w2, 'debate', 21, 4, 6)
        # clustering = get_data(w, w1, w2, 'debate', 21, 2, 2)
        clustering = get_data(data_name)
        if not clustering or 'tree' not in clustering:
          raise Exception('Failed to load clustering data for ' + data_name)

        entities = get_entity_data(data_name)
        # entities = []

        articles = get_article_info(data_name)
        if not articles or 'news' not in articles:
          raise Exception('Failed to load articles data for ' + data_name)

        id2sentences_words = get_sentences_words(data_name)

        id2entities = get_id2entity(data_name)
        id2words = get_id2words(data_name)


        global sentence_type

        sentence_type = get_sentence_type_info(data_name)


        topics_info = get_topics_info(data_name)
        if not topics_info:
          raise Exception('Failed to load topics info for ' + data_name)


        self.write({'id2sentences_words': id2sentences_words, 'id2words': id2words, 'id2entities': id2entities, 'tree': clustering['tree'], 'topics_info': topics_info ,'entities': entities, 'articles': articles, 'sentence_type': sentence_type})
      except Exception as e:
        import traceback
        error_msg = str(e)
        traceback.print_exc()
        print('Error in getDataHandler:', error_msg)
        self.set_status(500)
        self.write({'error': error_msg, 'traceback': traceback.format_exc()})
      
      # 先读数据



class getArticlesSimilarityMatrixHandler(tornado.web.RequestHandler):
    def post(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");
     

    def get(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS"); 
      print('...............checkClassNameHandler')
      
      params = self.get_argument('params')
      params = json.loads(params)
      article_ids = params['article_ids']
      # print(source1, source2)
      # similarity_matrix = get_articles_similarity(article_ids)

      # print('similarity matrix', similarity_matrix)

      # self.write({'similarity_matrix': similarity_matrix})

class getArticleSegmentsHandler(tornado.web.RequestHandler):
    def post(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");
     

    def get(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS"); 
      print('...............checkClassNameHandler')
      params = self.get_argument('params')
      params = json.loads(params)
      article_ids = params['article_ids']
      data = get_article_segements(article_ids)
      self.write({'article_segements': data})

class compareTwoArticlesHandler(tornado.web.RequestHandler):
    def post(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");
     

    def get(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS"); 
      print('...............checkClassNameHandler')
      
      params = self.get_argument('params')
      params = json.loads(params)
      article_ids = params['article_ids']

      print(article_ids)

      data = compare_two_articles(article_ids)

      self.write(data)



class setSentenceTypeHandler(tornado.web.RequestHandler):
    def post(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");
     

    def get(self):
      self.set_header('Access-Control-Allow-Origin','*')  # 添加响应头，允许指定域名的跨域请求
      self.set_header("Access-Control-Allow-Headers", "X-Requested-With");  
      self.set_header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS"); 
      print('...............checkClassNameHandler')
      
      params = self.get_argument('params')
      params = json.loads(params)
      s_id = params['s_id']
      s_type = params['type']

      # set_sentence_type(s_id, s_type)
    
      sentence_type[s_id] = s_type

      # print(s_id, s_type, sentence_type)

      path = './data/' + data_name + '/sentence_type.json'

      write_json(sentence_type, path)

      self.write({'mesg': 'ok'})





      # matrix, title_similarity, article1, article2 = compare_two_articles('', '', model, util)
      # self.write({'matrix': matrix, 'title_similarity': title_similarity, 'article1': article1, 'article2': article2})
      # self.write({'matrix': matrix, 'title_similarity': title_similarity })


if __name__ == "__main__":
    tornado.options.parse_command_line()
    # compare_two_articles()
    print('server running at 127.0.0.1:%d ...'%(tornado.options.options.port))
    print(client_file_root_path)
    app = tornado.web.Application(
        handlers=[
                  (r'/setSentenceType', setSentenceTypeHandler),
                  (r'/getData', getDataHandler),
                  (r'/getArticlesSimilarity', getArticlesSimilarityMatrixHandler),
                  (r'/getArticleSegments', getArticleSegmentsHandler),
                  (r'/compareTwoArticles', compareTwoArticlesHandler),
                  (r'/(.*)', tornado.web.StaticFileHandler, {'path': client_file_root_path,
                                               'default_filename': 'index.html'}) # fetch client files
                  ],
        debug=True,
    )


    http_server = tornado.httpserver.HTTPServer(app)
    http_server.listen(options.port)
    tornado.ioloop.IOLoop.instance().start()


    print('sever ok')
