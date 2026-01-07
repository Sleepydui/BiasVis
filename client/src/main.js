// The Vue build version to load with the `import` command
// (runtime-only or standalone) has been set in webpack.base.conf with an alias.
import Vue from 'vue'
import App from './App'
import router from './router'
import 'jquery'

Vue.config.productionTip = false
import api from './api/index.js'
Vue.prototype.$api = api

var buildCodes = false
import $ from 'jquery'
// 本地编译使用，不通用 改成true
window.$ = $

require('./api/global')
// https://www.npmjs.com/package/nodejieba
// 
// window.jieba = require("nodejieba")

import { stopwords } from './api/stopwords'

var _stopwords = new Set(stopwords)


// buildCodes = true

{
  window.CommunicateWithServer = function(type, paramsObj, url, callback) {
    if (buildCodes) {
      paramsObj = JSON.stringify(paramsObj)
      $.ajax({
        type: type,
        url: url,
        data: { 'params': paramsObj },
        dataType: "json",
        success: function(data) {
          callback(data);
        },
        error: function(err) {
          callback(err)
        }
      })
    } else {
      let formData = new URLSearchParams();
      formData.append("params", JSON.stringify(paramsObj));
      if (type == 'get') {
        api.get(url, formData, data => {
          callback(data)
        }, error => {
          callback(error)
        })
      } else if (type == 'post') {
        api.post(url, formData, data => {
          callback(data)
        }, error => {
          callback(error)
        })
      }
    }
  }
}

function removeStopwords(words) {
  let clean_words = []
  for (let word of words) {
    word = word.replace(/[^a-zA-Z ]/g, "")
    if (_stopwords.has(word) || entitySet.has(word)) {
      continue
    }
    clean_words.push(word)
  }

  return clean_words
}

window.removeStopwords = removeStopwords

window.entitySet = new Set()


window.hashString = function(str) {
  let num = 0;
  for (let i = 0; i < str.length; i++) {
    num = (num << 1) + (num << 3) + (str.charCodeAt(i) - 48) & 0xFFFFFFFF;
  }
  return Math.abs(num) % 10000000000000
}



// import Vuetify from 'vuetify'
// import 'vuetify/dist/vuetify.min.css'
// Vue.use(Vuetify)

import ElementUI from 'element-ui'
import 'element-ui/lib/theme-chalk/index.css'
import 'element-ui/lib/theme-chalk/fonts/element-icons.woff'
Vue.use(ElementUI)

import BootstrapVue from 'bootstrap-vue'
Vue.use(BootstrapVue)
import 'bootstrap/dist/css/bootstrap.css'
import 'bootstrap-vue/dist/bootstrap-vue.css'


import './assets/icon/iconfont.css'
import { library } from '@fortawesome/fontawesome-svg-core'
import { faUpload } from '@fortawesome/free-solid-svg-icons'
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'

library.add(faUpload)

Vue.component('font-awesome-icon', FontAwesomeIcon)

Vue.config.productionTip = false
import * as d3 from "d3"
window.d3 = d3

import * as seedrandom from "seedrandom"

window.seedrandom = seedrandom

import PriorityQueue from 'js-priority-queue'
window.PriorityQueue = PriorityQueue


seedrandom('hello.', { global: true });

// 不会每次random 都会变
// 

import store from './store/index.js';
new Vue({
  el: '#app',
  store,
  router,
  components: { App },
  template: '<App/>'
})
