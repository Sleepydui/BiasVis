<template>
  <div id='article_compare'>
    <div class="view_header">
      Article Comparison View
      <div style="display: inline-block; margin-left: 50px;">
        <span style="font-weight: bold; cursor: pointer;" @click="goBackMap">
          <i class="el-icon-back"></i>
        </span>
      </div>
      <span style="font-size: 12px; font-weight: 500; color: #303133; margin-left: 30px;">
        Sim.: {{ thre_sim }}
      </span>
      <div style="display: inline-block; margin-left: 5px; width: 80px">
        <el-slider style="height: 22px; font-size: 10px; line-height: 10px; margin-top: -23px;" v-model="thre_sim" :show-tooltip="false" :min="min_sim" :max="max_sim" @change="changeSimThre"></el-slider>
      </div>
      <span style="font-size: 12px; font-weight: 500; color: #303133; margin-left: 10px;">
        Text
      </span>
      <div style="display: inline-block; margin-left: 5px; width: 60px; font-size: 11px;">
        <select id="text_show" name="my-select" style="color: #303133; padding: 1px; border: 0.5px solid #eee">
          <option value="sim." selected>sim.</option>
          <option value="all">all</option>
          <option value="min.">min.</option>
        </select>
      </div>
    </div>
    <div id='setence_type' style="position: absolute; left: 60%; width: 40%; height: 25px;">
    </div>
    <div id='artilce_head_info' v-show="show_view">
      <div id='head_glyph_svg'>
      </div>
      <div class="article_head" id="left_head">
        <div class="news_title">
          <!-- Title: <span :style="{ color: source1_color }"> {{ source1_title }} </span> -->
          Title: <span> {{ source1_title }} </span>
        </div>
        <div class="news_source">
          Source: <span> {{ source1 }} </span>
        </div>
        <div class="news_date">
          Date: {{ source1_date }}
        </div>
        <!--    <div class='news_author'>
          Author: 
        </div> -->
      </div>
      <div class="article_head" id="right_head">
        <div class="news_title">
          <!-- Title: <span :style="{ color: source2_color }"> {{ source2_title }} </span> -->
          Title: <span> {{ source2_title }} </span>
        </div>
        <div class="news_source">
          Source: <span> {{ source2 }} </span>
        </div>
        <div class="news_date">
          Date: {{ source2_date }}
        </div>
        <!--   <div class='news_author'>
          Author: 
        </div> -->
      </div>
    </div>
    <div id='compare_view' v-show="show_view">
      <div id='compare_view_svg'>
      </div>
      <div id='left_article' class='article_view'>
        <div v-for="sentence in source1_sentences" class="sentence" :id="sentence['id']" v-html="sentence['text_html']" v-on:mouseover="alignSetence($event, sentence['id'], 'left')" v-on:mouseout="resetAlign($event, sentence['id'], 'left')" @click="handleRightClick($event, sentence['id'])">
        </div>
      </div>
      <div id='right_article' class='article_view'>
        <div v-for="sentence in source2_sentences" class="sentence" :id="sentence['id']" v-html="sentence['text_html']" v-on:mouseover="alignSetence($event, sentence['id'], 'left')" v-on:mouseout="resetAlign($event, sentence['id'], 'left')" @click="handleRightClick($event, sentence['id'])">
        </div>
      </div>
      <div id="sentence_type" style="position:absolute; left: -1000px; top: -1000px;">
        <div style="float: right" @click="closeType">
          <i class="el-icon-close"></i>
        </div>
        <div v-for="type in s_types">
          <span @click="chooseType(type)" class="s_type" :id="type"> {{ type }} </span>
        </div>
      </div>
    </div>
    <!--     <div id='compare_control'>
    </div> -->
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

// import { getMiddleEntities, updateMiddleText } from './process.js'
import { addMiddleKeywords } from './middle_words.js'
import { drawMiddleSetences, alignAllRectsWithDiv } from './middle_setence.js'

import { splitSentence, getkeywords, getWordsFromSentence, getAllWordsFromSentence, getKeywordsFromSentence } from './text_process.js'

import { calSentenceSim, addSVGs, alignSentence, resetOriginal, getTopSimSentence, drawHeadGlyph, drawMiddleLine, goLense, hilightHtmlWords } from './text_align.js'

export default {
  name: 'article_compare',
  data() {
    return {
      'div_id': '#article_compare',
      'source1_title': '',
      'source2_title': '',
      'source1': '',
      'source2': '',
      'source1_color': 'black',
      'source2_color': 'black',
      'source1_date': '',
      'source2_date': '',
      'source1_paragraphs_segments': [],
      'source2_paragraphs_segments': [],
      'source1_sentences': [],
      'source2_sentences': [],
      'highlightedEntity': '',
      'h_types': ['GPE', 'LOC', 'PERSON'],
      'show_view': true,
      'bar_height': 10,
      'sentence_width': 0,
      'entity_shown': {},
      'show_all': true,
      'decay_opacity': 0.3,
      'left_article_content': '',
      'right_article_content': '',
      'min_sim': 2,
      'max_sim': 10,
      'thre_sim': 4,
      'mouse_x': 0,
      'mouse_y': 0,
      'text_show': 'all',
      'id2index': {},
      'id2sentence': {},
      'offset1': 0,
      'offset2': 0,
      // 's_types': ['argument', 'quote', 'other']
      's_types': ['fact', 'quote', 'claim']

    }
  },

  computed: {
    ...mapGetters(['compareArticle', 'selectHexagon', 'clickEntityOfComparisonView', 'getTwoNewsMeida', 'selectEntityForComparison']),
  },

  mounted: function() {

    let self = this

    self.thre_sim = Global.thre_sim

    let text_selector = document.getElementById('text_show')

    text_selector.addEventListener('change', function() {
      self.text_show = this.value
      self.changeTextShow()
    })

    this.sentenceColorScale = function(type) {
      if (type == 'fact') {
        // return '#555555'
        return '#bebada'
      }
      if (type == 'quote') {
        return '#80b1d3'
        // return '#377eb8'
      }

      if (type == 'claim') {
        return '#fb8072'
        // return '#e41a1c'
      }

      return '#bebada'

      // return '#e8e8e8'
    }

    this.addSentenceType()

    this.initCanvas()

    if (Global.comparedArticles != null) {
      this.show_view = true
      this.buildViewOneByOne()
      // this.goAlign()
      // this.addMiddleKeywords()
    }
  },

  watch: {
    compareArticle: function() {
      this.show_view = true
      this.initCanvas()
      this.buildViewOneByOne()
    },
    selectHexagon: function() {
      this.initCanvas()
      d3.select('#compare_svg').remove()
    },
    // clickEntityOfComparisonView: function() {
    //   // this.changeTextShow()
    //   let self = this
    //   self.$nextTick(() => {
    //     self.addMiddleKeywords()
    //     updateMiddleText(self)
    //   })
    // },
    getTwoNewsMeida: function() {
      return
      Global.comparedArticles = Global.articleIds.slice(0, 1).map(d => {
        return Global.articleDetails[d]
      })

      this.show_view = true
      this.initCanvas()
      this.buildViewOneByOne()
    },
    selectEntityForComparison: function() {
      let self = this

      self.highlightSentenceWithEntity(Global.selectedEntity)
    }
  },
  methods: {

    initCanvas: function() {

      let self = this

      self.div_id = '#compare_view'


      let width = $(self.div_id).width(),
        height = $(self.div_id).height()

      // self.show_view = false
      self.source1_title = ''
      self.source2_title = ''
      self.source1 = ''
      self.source2 = ''
      self.source1_color = 'black'
      self.source2_color = 'black'
      self.source1_date = ''
      self.source2_date = ''
      self.source1_paragraphs_segments = []
      self.source2_paragraphs_segments = []
      self.source1_sentences = []
      self.source2_sentences = []
      self.sentence_aligned = {}
      self.thre_sim = Global.thre_sim

      self.mouse_x = 0
      self.mouse_y = 0
      self.offset1 = 0
      self.offset2 = 0
      self.id2index = {}

      // $('#left_article').empty()
      // $('#right_article').empty()

      // $('#head_glyph_svg').empty()
      // $('#compare_view_svg').empty()


      $('#right_article').hide()
      $('#left_article').hide()
      $('#left_head').hide()
      $('#right_head').hide()
      $('#compare_view_svg').empty()
    },




    buildViewOneByOne: function() {
      // https://towardsdatascience.com/explorations-in-named-entity-recognition-and-was-eleanor-roosevelt-right-671271117218
      // NER的分类
      // 
      let self = this

      let source1_paragraphs_segments = ''
      let source2_paragraphs_segments = ''

      self.show_right = false

      if (Global.comparedArticles.length == 0) {
        return
      }


      if (Global.comparedArticles.length == 1) {

        $('#compare_view_svg').empty()

        showLeft(true)
        showRight(false)
        adjustLeftArticleWidth('whole')
        self.show_right = false

        let keywords_info = getkeywords(Global.comparedArticles[0][0])
        // console.log(keywords_info)
        let source1_paragraphs_segments = self.getSegments(Global.comparedArticles[0][0], Global.comparedArticles[0][Global.contentIndex], keywords_info)


        source1_paragraphs_segments.forEach(d => {
          self.source1_sentences = self.source1_sentences.concat(d['sentences'])
        })

        self.$nextTick(() => {
          $('div.sentence').css({ 'display': 'block', 'pointer-events': 'auto', 'position': 'static' })
          $('.compress_sentence').removeClass('compress_sentence')
          self.setWordColor(Global.comparedArticles[0][0])
        })

      }


      if (Global.comparedArticles.length > 1) {

        self.show_right = true

        $('div.sentence').css({ 'display': 'none', 'pointer-events': 'none', 'position': 'absolute' })

        // console.log("???????????????????????")

        showLeft(true)
        showRight(true)
        adjustLeftArticleWidth('part')

        let keywords_info1 = getkeywords(Global.comparedArticles[0][0])



        let source1_paragraphs_segments = self.getSegments(Global.comparedArticles[0][0], Global.comparedArticles[0][Global.contentIndex], keywords_info1)

        let keywords_info2 = getkeywords(Global.comparedArticles[1][0])

        let source2_paragraphs_segments = self.getSegments(Global.comparedArticles[1][0], Global.comparedArticles[1][Global.contentIndex], keywords_info2)

        calSentenceSim(self, source1_paragraphs_segments, source2_paragraphs_segments)

        source1_paragraphs_segments.forEach(d => {
          self.source1_sentences = self.source1_sentences.concat(d['sentences'])
        })

        source2_paragraphs_segments.forEach(d => {
          self.source2_sentences = self.source2_sentences.concat(d['sentences'])
        })

        // console.log(self.source1_sentences, self.source2_sentences)

        self.$nextTick(() => {
          addSVGs(self)
          self.goAlign()
          self.setWordColor(Global.comparedArticles[0][0])
          // addMiddleKeywords(self, self.sentences1, self.sentences2)
        })

        $('#right_article').show()
      }

      function showLeft(tag) {
        // self.leftColor = Global.divergingWordColor(0)
        // if (Global.comparedArticles[0][Global.sourceIndex] == Global.source1name) {
        //   // self.leftColor = Global.divergingWordColor(1)
        // }

        if (tag) {
          $('#left_article').show()
          $('#left_head').show()
          self.setBasicInfo(Global.comparedArticles[0], 'source1')
        } else {
          $('#left_article').hide()
          $('#left_head').hide()
        }
      }

      function showRight(tag) {
        // self.rightColor = Global.divergingWordColor(0)
        // if (Global.comparedArticles[1][1] == 'cnn') {
        //   // self.rightColor = Global.divergingWordColor(1)
        // }
        if (tag) {
          $('#right_article').show()
          $('#right_head').show()
          self.setBasicInfo(Global.comparedArticles[1], 'source2')
        } else {
          $('#right_article').hide()
          $('#right_head').hide()
        }
      }

      function adjustLeftArticleWidth(type) {
        if (type == 'whole') {
          $('#left_article').css('width', '98%')
          $('#left_article').css('text-align', 'left')
          $('#left_head').css('width', '98%')
          $('#left_head').css('text-align', 'left')
        } else {
          $('#left_article').css('width', '43%')
          $('#left_article').css('text-align', 'right')
          $('#left_head').css('width', '43%')
          $('#left_head').css('text-align', 'right')
        }
      }

    },

    alignSetence: function(event, source, direction) {
      let self = this
      return
      self.mouse_x = event.clientX
      self.mouse_y = event.clientY

      if (!self.show_right) {
        return false
      }
      if (self.aligned_ids.indexOf(source) < 0) {
        return
      }


      if (self.sentence_aligned[source]) {
        return
      }

      self.sentence_aligned[source] = true

      let target = ''

      if (direction == 'left') {
        target = self.sim_matrix[source]['max_ids'][0]
      } else {
        let max_sim = 0
        for (let left_s in self.sim_matrix) {
          let max_ids = self.sim_matrix[left_s]['max_ids']
          for (let i = 0; i < max_ids.length; i++) {
            // 从右侧往左侧找，要找左侧最大的
            if (max_ids[i] == source && self.sim_matrix[left_s]['max_word_num'] > max_sim) {
              target = left_s
              max_sim = self.sim_matrix[left_s]['max_word_num']
              // console.log(i, left_s)
            }
          }
        }
        // for (let left_s in self.sim_matrix) {
        //   if (self.sim_matrix[left_s]['max_id'] == source) {
        //     target = left_s
        //     break
        //   }
        // }
      }
      // console.log('???', target)

      let original_y = $('#' + source).position().top

      // if (direction == 'left') {
      //   goLense(self, source, self.sentences1)
      //   goLense(self, target, self.sentences2)
      // } else {
      //   goLense(self, source, self.sentences2)
      //   goLense(self, target, self.sentences1)
      // }

      $("#" + source).addClass('aligned_sentence')
      $("#" + target).addClass('aligned_sentence')

      alignSentence(self, source, target, direction, original_y)
      if (direction == 'left') {
        // addMiddleKeywords(self, [self.id2sentence[source]], [self.id2sentence[target]])
      } else {
        // addMiddleKeywords(self, [self.id2sentence[target]], [self.id2sentence[source]])
      }

      self.sentence_line_g.selectAll('*').remove()
    },
    resetAlign: function(event, source, direction) {
      // console.log('mouse out')
      return
      let self = this

      if (self.aligned_ids.indexOf(source) < 0) {
        return
      }


      let x = event.clientX
      let y = event.clientY
      // 手动判断一些鼠标位置，给html文字添加了span后，mouseover来回抖动
      // 
      if (x < self.left_article_x || x > self.right_article_x) {
        if (Math.sqrt((self.mouse_x - x) * (self.mouse_x - x) + (self.mouse_y - y) * (self.mouse_y - y)) < 5) {
          return
        }
      }

      if (!self.show_right) {
        return false
      }

      let target = ''

      if (direction == 'left') {
        target = self.sim_matrix[source]['max_ids'][0]
      } else {
        let max_sim = 0
        for (let left_s in self.sim_matrix) {
          let max_ids = self.sim_matrix[left_s]['max_ids']
          for (let i = 0; i < max_ids.length; i++) {
            if (max_ids[i] == source && self.sim_matrix[left_s]['max_word_num'] > max_sim) {
              target = left_s
              max_sim = self.sim_matrix[left_s]['max_word_num']
              // console.log(i, left_s)
            }
          }
        }
      }
      d3.selectAll('.entity_name')
        .style('text-decoration', () => {
          return ''
        })

      $("#" + source).removeClass('aligned_sentence')
      $("#" + target).removeClass('aligned_sentence')
      self.sentence_aligned[source] = false
      self.sentence_aligned[target] = false
      self.offset1 = 0
      self.offset2 = 0
      // addMiddleKeywords(self, self.sentences1, self.sentences2)
      resetOriginal(self, source, target)
    },

    goAlign: function() {
      let self = this

      if (!self.show_right) {
        return false
      }

      let pair_ids = getTopSimSentence(self, self.thre_sim)

      // drawHeadGlyph(self, pair_ids)
      // 

      self.all_left_ids = self.sentences1.map(d => d.id)
      self.all_right_ids = self.sentences2.map(d => d.id)

      self.pair_ids = pair_ids

      let left_ids = []
      let right_ids = []

      let ids = []

      pair_ids.forEach(d => {
        ids.push(d[0])
        ids.push(d[1])
        left_ids.push(d[0])
        right_ids.push(d[1])
      })

      self.aligned_ids = Array.from(new Set(ids))
      self.left_ids = Array.from(new Set(left_ids))
      self.right_ids = Array.from(new Set(right_ids))

      // self.left_ids = self.sentences1.map(d => d.id)
      // self.right_ids = self.sentences2.map(d => d.id)

      // console.log('aligned_ids', self.aligned_ids)
      // console.log('left_ids', self.left_ids)
      // console.log('right_ids', self.right_ids)

      if (self.text_show == 'sim.') {
        self.highlightAlignedText()
      } else {
        if (self.text_show == 'min.') {
          self.compressText()
        }
      }


      drawMiddleSetences(self, self.sentences1, self.sentences2, pair_ids)

      alignAllRectsWithDiv(self, self.left_ids, self.right_ids)

      // console.log('top ids', ids)


    },



    setWordColor: function(id) {
      // let topic_color = d3.color(Global.topicColorScale(Global.id2topics[id][0][0])).brighter(1)
      // let topic_color = Global.topicColorScale(Global.id2topics[id][0][0])
      let topic_color = '#888'
      $('.word_topic').css('border-bottom', '2px solid ' + topic_color)
      // $('.word_topic').css('text-decoration-color', topic_color)
    },


    getSegments: function(id, paragraphs_segments, keywords_info) {
      let self = this
      let new_s_p = []
      let index = 0
      const punctuationRegex = /[^\u4e00-\u9fa5\w]/
      let sentences_words = Global.id2sentences_words[id]
      // 去掉标点
      for (let i = 0; i < paragraphs_segments.length; i++) {
        let paragraph = paragraphs_segments[i]
        let p_id = 'p' + Math.floor(Math.random() * 10000000)
        let new_sentences = []
        for (let j = 0; j < paragraph.length; j++) {
          let sentence = paragraph[j].trim()
          // let s_id = 's' + Math.floor(Math.random() * 10000000)
          let s_id = 's' + id + hashString(sentence)
          // console.log(sentence)
          if (sentence == 'Read More' || sentence == 'NEW You can now listen to Fox News articles!') {
            continue
          }
          // new_sentences.push({ 'id': s_id, 'segments': splitSentence(id, sentence) })
          // new_sentences.push({ 'id': s_id, 'text_html': splitSentence(id, sentence, keywords_info), 'sentence_words': getWordsFromSentence(sentence), 'all_words': getAllWordsFromSentence(sentence), 'sentence': sentence, 'index': index })
          new_sentences.push({
            'id': s_id,
            'text_html': splitSentence(id, sentence, keywords_info),
            'words': getKeywordsFromSentence(sentences_words[i][j]),
            'all_words': sentences_words[i][j].filter(d => {
              return !punctuationRegex.test(d)
            }),
            'sentence': sentence,
            'index': index
          })

          self.id2index[s_id] = index
          index = index + 1
        }
        new_s_p.push({ 'id': p_id, 'sentences': new_sentences })
      }
      return new_s_p

    },

    changeSimThre: function() {
      let self = this
      console.log(self.thre_sim)
      Global.thre_sim = self.thre_sim
      self.$store.state.changeArticleSim = Math.random()
      if (self.show_view && self.show_right) {
        self.goAlign()
      }

    },

    changeTextShow: function() {
      let self = this
      if (self.text_show == 'all') {
        alignAllRectsWithDiv(self, self.all_left_ids, self.all_right_ids)
      } else {
        alignAllRectsWithDiv(self, self.left_ids, self.right_ids)
        // if (self.text_show == 'min.') {
        //   self.compressText()
        // } else {
        //   self.highlightAlignedText()
        // }
      }

      // addMiddleKeywords(self, self.sentences1, self.sentences2)

      drawMiddleLine(self, self.pair_ids, 0, null, null, null)
    },

    highlightAlignedText: function() {
      let self = this
      let ids = self.aligned_ids
      self.sentences1.forEach(d => {
        if (ids.indexOf(d.id) >= 0) {
          // console.log(ids.indexOf(d.id))
          $('#' + d.id).removeClass('compress_sentence')
        } else {
          // console.log(ids.indexOf(d.id), d.id)
          $('#' + d.id).addClass('compress_sentence')
        }
      })

      self.sentences2.forEach(d => {
        if (ids.indexOf(d.id) >= 0) {
          $('#' + d.id).removeClass('compress_sentence')
        } else {
          $('#' + d.id).addClass('compress_sentence')
        }
      })
    },

    compressText: function() {
      let self = this
      self.sentences1.forEach(d => {
        $('#' + d.id).addClass('compress_sentence')
        // $('#' + d.id).css('font-size', '6px')
      })

      self.sentences2.forEach(d => {
        $('#' + d.id).addClass('compress_sentence')
        // $('#' + d.id).css('font-size', '6px')
      })
    },

    highlightSentenceWithEntity: function(entity) {
      let self = this
      // 人民有空格
      let entities = []
      let sentences1 = []
      let sentences2 = []
      // entities.push(entity)
      entities = entity.split(' ')

      // entities.push(entity.split(' ')[0])
      // entities.push(entity.split(' ')[1])

      self.sentences1.forEach(d => {
        if (action(d.sentence, entities, d.id, 'source1')) {
          sentences1.push(d)
        }
      })

      self.sentences2.forEach(d => {
        if (action(d.sentence, entities, d.id, 'source2')) {
          sentences2.push(d)
        }
      })

      // addMiddleKeywords(self, sentences1, sentences2)
      // drawMiddleLine(self, self.pair_ids, 0)
      self.sentence_line_g.selectAll('*').remove() // 去掉中间的线

      function action(sentence, entities, id, source) {
        let some = []
        let tag = false
        for (let i = 0; i < entities.length; i++) {
          let e = entities[i]
          if (match(sentence, e)) {
            tag = true
            break
          }
        }

        if (tag) {
          hilightHtmlWords(id, entities)
          self.head_svg.select('#s_glyph_' + id).style('opacity', 1)
          $('#' + id).removeClass('compress_sentence')
          $('#' + id).addClass('aligned_sentence')

        } else {
          $('#' + id).addClass('compress_sentence')
          self.head_svg.select('#s_glyph_' + id).style('opacity', 0.1)
        }
        return tag

      }

      function match(s, w) {
        let re = new RegExp(w, 'gi')
        return s.match(re)
      }
    },

    setBasicInfo: function(article, source) {
      let self = this

      const formatTime = d3.timeFormat("%Y-%m-%d %H:%M:%S")

      if (article[Global.sourceIndex] == Global.source1name) {
        self[source + '_color'] = Global.source1Color
      } else {
        self[source + '_color'] = Global.source2Color
      }

      if (article[Global.sourceIndex] == Global.source1name) {
        self[source] = Global.source1
      } else {
        self[source] = Global.source2
      }


      self[source + '_title'] = article[Global.titleIndex]
      self[source + '_date'] = formatTime(article[Global.dateIndex])

      // 


      // let paragraphs = article[3].split('\n')

      // self[source + '_paragraphs'] = paragraphs.filter(d => {
      //   return d.length > 2
      // })
    },

    goBackMap: function() {
      this.$store.state.goBackMap = Math.random()
    },

    chooseType: function(type) {
      // console.log(type)
      let self = this
      $('.s_type').css('background-color', 'white')
      $('#' + type).css('background-color', this.sentenceColorScale(type))

      $('#' + this.s_id).css('border', '1px solid ' + this.sentenceColorScale(type))

      this.sentence_g.select('#rect' + this.s_id).style('fill', self.sentenceColorScale(type))

      let paramsObj = { 's_id': this.s_id, 'type': type }
      Global.sentenceType[this.s_id] = type

      CommunicateWithServer('get', paramsObj, 'setSentenceType', data => {
        console.log('success')
      })

    },
    handleRightClick: function(event, s_id) {
      // console.log('ddf')
      // 
      $('#sentence_type').css({ 'left': this.left_article_x + this.middle_width * 0.1 + 'px', 'top': this.top_y + $('#' + s_id).position().top + 'px' })
      $('.s_type').css('background-color', 'white')

      let type = Global.sentenceType[s_id]
      // console.log(type)
      if (type != undefined) {
        $('#' + type).css('background-color', this.sentenceColorScale(type))
      }



      this.s_id = s_id
    },

    closeType: function() {
      $('#sentence_type').css('left', -1000 + 'px')
    },
    addSentenceType: function() {


      let self = this
      let id = 'setence_type'

      $('#' + id).empty()

      let height = $('#' + id).height(),
        width = Math.max(0, $('#' + id).width() - 50)

      let svg = d3.select('#' + id).append('svg')
        .attr('width', width)
        .attr('height', height)

      let types = self.s_types

      let w = width * 0.2

      let g = svg.selectAll('g')
        .data(types)
        .enter()
        .append('g')
        .attr('transform', (d, i) => {
          return 'translate(' + i * w + ', 0' + ')'
        })

      let rh = height * 0.6

      g.append('rect')
        .attr('x', 0)
        .attr('y', (height - rh) / 2 - 1)
        .attr('width', rh)
        .attr('height', rh)
        .style('fill', d => {
          return self.sentenceColorScale(d)
        })
      g.append('text')
        .attr('x', rh + 2)
        .attr('y', height / 2)
        .attr('text-anchor', 'start')
        .attr('alignment-baseline', 'middle')
        .text(d => d)
        .style('font-weight', 500)
        .style('font-size', '12px')
        .style('font', 'Roboto')

    }
  }
}

</script>
<style>
#article_compare {
  position: absolute;
  width: 100%;
  height: 100%;
  overflow-y: hidden;
  overflow-x: hidden;
}

#artilce_head_info {
  position: absolute;
  top: 35px;
  height: 100px;
  width: 100%;
  background-color: white;
}

#head_glyph_svg {
  position: absolute;
  top: 0px;
  width: 100%;
  height: 100px;
}


.article_head {
  position: absolute;
  font-size: 0.9rem;
  font-weight: bold;
  top: 0px;
  height: 100%;
  border: 1px solid #eee;
  padding: 2px 2px 2px 2px;
  background-color: white;
}

#left_head {
  position: absolute;
  left: 10px;
  padding: 2px 2px 2px 2px;
  width: calc(40%);
  text-align: right;
}

#right_head {
  position: absolute;
  left: calc(58%);
  padding: 2px 2px 2px 2px;
  width: 40%;
  text-align: left;
}

#compare_view {
  position: absolute;
  top: 135px;
  bottom: 0px;
  width: 100%;
  /*height: 100%;*/
  overflow-y: auto;
  overflow-x: hidden;
}



#left_article {
  position: absolute;
  left: 10px;
  top: 10px;
  width: calc(40%);
  text-align: left;
  /*overflow-y: auto;*/
}


#right_article {
  position: absolute;
  top: 10px;
  left: calc(4px + 58%);
  width: 40%;
  text-align: left;
}



#compare_view_svg {
  position: absolute;
  top: 0px;
  width: 100%;
  overflow-y: auto;
  overflow-x: hidden;
}


#compare_control {
  position: absolute;
  bottom: 0px;
  height: 40px;
  width: 100%;
  border-top: 1px solid #eee;
  /*background-color: yellow;*/
}


.article_view {
  /*padding: 5px 5px 5px 5px;*/

}


.article_content {
  font-size: 0.8rem;
  position: absolute;
  /*padding: 5px 5px 5px 5px;*/
  top: 10px;
}



.compress_sentence {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
  /*background-color: #cccccc;*/
  opacity: 0.4;
  font-size: 6px !important;
}

.aligned_sentence {
  font-size: 14px;
  /*border: 1px solid #888;*/
  /*border-top: 1px solid #888 !important;*/
}

span.underline {
  background-color: #ccc;
  color: black;
  /*text-decoration: underline;*/
  /*text-decoration-color: red;*/
  display: inline-block;
}


#sentence_type {
  background-color: white;
  width: 100px;
  border: 1px solid gray;
  text-align: left;
}

span.s_type {
  width: 40px;
  border: 0.5px solid gray;
  font-size: 0.9rem;
  cursor: pointer;

}



div.sentence {
  padding: 5px 5px 5px 5px !important;
  /*line-height: 0px;*/
  overflow: hidden;
  opacity: 1;
  position: absolute;
  width: 100%;
  font-size: 0.7rem;
  line-height: 1.4;
  display: none;
  pointer-events: none;
  /*border-top: 0.5px solid #ccc;*/
  border: 0.5px solid #eee;
}



div.paragraphs {
  /*border: 1px solid #eee;*/
  margin-top: 2px;
  padding: 2px 2px 2px 2px;
}

/*Nationalities or religious or political groups.*/
.NORP {
  /*background-color: #ccc;*/

}

.word_segment {
  /*display: inline-block;*/
  /*box-sizing: border-box;*/
  /*padding: 0px;*/
  padding-left: 1px;
}

.word_topic {
  /*background-color: yellow;*/
  /*text-decoration: underline;*/
  display: inline-block;
}

/*location*/
.GPE {
  background-color: #cab2d6;
}

.LOC {
  background-color: #cab2d6;
}

/*gree*/
.PERSON {
  /*background-color: #eee;*/
  /* text-decoration: underline;
  text-decoration-color: #888;*/
  border-bottom: 2px solid #888;
  display: inline-block;
}

.ORG {
  /*background-color: #b2df8a;*/
}

.alert {
  padding: 0 0 0 0 !important;
}

span {
  /*padding: 2px 2px 2px 2px;*/
  margin-left: 1px;
}


.article_view {}

</style>
