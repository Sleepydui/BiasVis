<template>
  <div id='article_compare'>
    <div class="view_header">
      Article Comparison View
      <div style="display: inline-block; margin-left: 50px;">
        <span style="font-weight: bold; cursor: pointer;" @click="goBackMap">
          <i class="el-icon-back"></i>
        </span>
      </div>
    </div>
    <div id='compare_canvas'>
    </div>
    <div id='compare_view' v-show="show_view">
      <div id='left_article' class='article_view'>
        <div class="article_head">
          <div class="news_title">
            <!-- Title: <span :style="{ color: source1_color }"> {{ source1_title }} </span> -->
            Title: <span> {{ source1_title }} </span>
          </div>
          <div class="news_source">
            Source: <span :style="{ color: source1_color }"> {{ source1 }} </span>
          </div>
          <div class="news_date">
            Date: {{ source1_date }}
          </div>
        </div>
        <div class="article_content" id="left_content">
          <div v-for="paragraph in source1_paragraphs_segments" class="paragraphs" :id="paragraph['id']">
            <div v-for="sentence in paragraph['sentences']" class="sentence" :id="sentence['id']">
              <svg :width="sentence_width" :height="bar_height" top="0px">
                <rect :width="sentence['width']" :x="sentence_width - sentence['width']" :height="bar_height" :style="{fill: source1_color}">
                </rect>
              </svg>
              <div v-show="sentence['shown']">
                <span v-for="segment in sentence['segments']" :class="segment[3]" v-on:mouseover="highlightEntity(segment)" v-on:mouseout="removeHilight()">
                  {{ segment[0]}}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div id='right_article' class='article_view'>
        <div class="article_head">
          <div class="news_title">
            <!-- Title: <span :style="{ color: source2_color }"> {{ source2_title }} </span> -->
            Title: <span> {{ source2_title }} </span>
          </div>
          <div class="news_source">
            Source: <span :style="{ color: source2_color }"> {{ source2 }} </span>
          </div>
          <div class="news_date">
            Date: {{ source2_date }}
          </div>
        </div>
        <div class="article_content" id="right_content">
          <div v-for="paragraph in source2_paragraphs_segments" class="paragraphs" :id="paragraph['id']">
            <div v-for="sentence in paragraph['sentences']" class="sentence" :id="sentence['id']">
              <svg :width="sentence_width" :height="bar_height">
                <rect :width="sentence['width']" x="0" :height="bar_height" :style="{fill: source2_color}">
                </rect>
              </svg>
              <div v-show="sentence['shown']">
                <span v-for="segment in sentence['segments']" :class="segment[3]" v-on:mouseover="highlightEntity(segment)" v-on:mouseout="removeHilight()">
                  {{ segment[0]}}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div id='compare_control'>
      <el-switch v-model="show_text" active-text="show text" @change="changeTextShow">
      </el-switch>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

import { getMiddleEntities, updateMiddleText } from './process.js'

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
      'highlightedEntity': '',
      'h_types': ['GPE', 'LOC', 'PERSON'],
      'show_view': false,
      'bar_height': 10,
      'sentence_width': 0,
      'show_text': false,
      'entity_shown': {},
      'show_all': true,
      'decay_opacity': 0.3
    }
  },

  computed: {
    ...mapGetters(['compareArticle', 'selectHexagon', 'clickEntityOfComparisonView']),
  },

  mounted: function() {

    if (Global.comparedArticles != null) {

      this.initCanvas()
      this.buildViewOneByOne()
      // this.addMiddleKeywords()
    }
  },

  watch: {
    compareArticle: function() {

      // Global.comparedArticles = [
      //   [218, "cnn"],
      //   [2486, 'foxnews']
      // ]

      this.show_view = true
      this.initCanvas()
      this.buildViewOneByOne()


      // this.addMiddleKeywords()
    },
    selectHexagon: function() {
      this.initCanvas()
      d3.select('#compare_svg').remove()
    },
    clickEntityOfComparisonView: function() {
      // this.changeTextShow()
      let self = this
      self.$nextTick(() => {
        self.addMiddleKeywords()
        updateMiddleText(self)
      })
    }
  },
  methods: {

    initCanvas: function() {

      let self = this

      self.div_id = '#compare_view'


      let width = $(self.div_id).width(),
        height = $(self.div_id).height()

      // self.svg = d3.select(self.div_id).append('svg')
      //   .attr('width', width)
      //   .attr('height', height)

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

      $('#right_article').hide()
      $('#left_article').hide()
    },

    addMiddleKeywords: function() {
      let self = this


      let article_view_height = Math.max($('#left_content').height(), $('#right_content').height()) + $('#left_content').position().top
      let article_head_height = $('.article_head').height()
      let article_body_height = article_view_height - article_head_height
      let width = $('#compare_view').width()

      self.left_article_x = $('#left_article').width() + 16
      self.right_article_x = width - self.left_article_x - 16
      self.top_y = $('.article_content').position().top + 20

      d3.select('#compare_svg').remove()

      let svg = d3.select('#compare_view').append('svg')
        .attr('width', width)
        .attr('height', article_view_height + 20)
        .attr('id', 'compare_svg')

      let scrollbar_width = document.getElementById('compare_view').offsetWidth - document.getElementById('compare_view').clientWidth


      // svg.append('rect').style('fill', '#eee')
      //   .attr('width', width)
      //   .attr('height', article_view_height)


      let line_g = svg.append('g')
        .attr('transform', 'translate(0,' + self.top_y + ')')

      let rect_g = svg.append('g')
        .attr('transform', 'translate(0,' + self.top_y + ')')

      let entity_g = svg.append('g')
        .attr('transform', 'translate(0,' + self.top_y + ')')


      self.entity_g = entity_g
      self.line_g = line_g
      self.rect_g = rect_g
      self.width = width
      self.scrollbar_width = scrollbar_width


      // getMiddleEntities(self)




      // entity_g.selectAll('g')
      //   .data(entity_array)
      //   .enter()
      //   .append('g')
      //   .append('text')
      //   .text(d => d['entity'])
      //   .attr('x', width / 2 - scrollbar_width / 2)
      //   .attr('y', d => {
      //     return d['y']
      //   })
      //   .attr('text-anchor', 'middle')
      //   .attr('alignment-baseline', 'middle')
      //   .style('font-size', '0.6rem')



    },


    buildViewOneByOne: function() {
      // https://towardsdatascience.com/explorations-in-named-entity-recognition-and-was-eleanor-roosevelt-right-671271117218
      // NER的分类
      // 
      // 0, id, 1: source, '2': title, 3: 'content', '4': entity, '5': keywords, '6': date
      let self = this



      let source1_paragraphs_segments = ''
      let source2_paragraphs_segments = ''



      if (Global.comparedArticles.length == 1) {

        showLeft()

        let paramsObj = { 'article_ids': [Global.comparedArticles[0][0]] }
        let Url = 'getArticleSegments'

        // CommunicateWithServer('get', paramsObj, Url, data => {
        //   source1_paragraphs_segments = self.process(data['article_segements'][0], 'left')
        //   self.updateBar(source1_paragraphs_segments, source2_paragraphs_segments)
        //   // dom 更新完成后执行代码
        //   self.$nextTick(() => {
        //     self.addMiddleKeywords()
        //     getMiddleEntities(self)
        //   })

        // })
      }

      return 




      if (Global.comparedArticles.length > 1) {

        showLeft()
        showRight()

        let paramsObj = { 'article_ids': [Global.comparedArticles[0][0], Global.comparedArticles[1][0]] }
        let Url = 'getArticleSegments'

        CommunicateWithServer('get', paramsObj, Url, data => {
          source1_paragraphs_segments = self.process(data['article_segements'][0], 'left')
          self.updateBar(source1_paragraphs_segments, source2_paragraphs_segments)
          source2_paragraphs_segments = self.process(data['article_segements'][1], 'right')
          self.updateBar(source1_paragraphs_segments, source2_paragraphs_segments)

          self.$nextTick(() => {
            self.addMiddleKeywords()
            getMiddleEntities(self)
          })

        })
        $('#right_article').show()
      }

      function showLeft() {
        self.leftColor = Global.divergingWordColor(0)
        if (Global.comparedArticles[0][1] == 'cnn') {
          self.leftColor = Global.divergingWordColor(1)
        }
        self.setBasicInfo(Global.comparedArticles[0], 'source1')
        $('#left_article').show()
      }

      function showRight(argument) {
        self.rightColor = Global.divergingWordColor(0)
        if (Global.comparedArticles[1][1] == 'cnn') {
          self.rightColor = Global.divergingWordColor(1)
        }
        self.setBasicInfo(Global.comparedArticles[1], 'source2')
        $('#left_article').show()
      }

    },

    updateBar: function(source1_paragraphs_segments, source2_paragraphs_segments) {
      let self = this
      let max_sentence_length = 0

      let sentence_width = $('#right_article').width()

      max_sentence_length = Math.max(max_sentence_length, self.getMaxSentenceLength(source1_paragraphs_segments))
      max_sentence_length = Math.max(max_sentence_length, self.getMaxSentenceLength(source2_paragraphs_segments))

      console.log('max_sentence_length', max_sentence_length)

      let scale = d3.scaleLinear().domain([0, max_sentence_length]).range([0, sentence_width])

      self.setSentenceWidth(source1_paragraphs_segments, scale)
      self.setSentenceWidth(source2_paragraphs_segments, scale)

      self.sentence_width = sentence_width

      if (source1_paragraphs_segments != '') {
        self.source1_paragraphs_segments = source1_paragraphs_segments
      }
      if (source2_paragraphs_segments != '') {
        self.source2_paragraphs_segments = source2_paragraphs_segments
      }
      console.log(source1_paragraphs_segments)
    },

    highlightEntity: function(segment) {
      let self = this
      // console.log(segment)
      let entity = segment[0],
        type = segment[1],
        cls = segment[2]

      let h_types = this.h_types

      if (h_types.indexOf(type) < 0) {
        return
      }

      console.log('color', segment)

      self.removeHilight()

      self.highlightedEntity = cls

      let left_elements = document.getElementById('left_article').getElementsByClassName(cls)

      for (let i = 0; i < left_elements.length; i++) {
        left_elements[i].style['border'] = '1.5px solid ' + self.leftColor
      }

      let right_elements = document.getElementById('right_article').getElementsByClassName(cls)

      for (let i = 0; i < right_elements.length; i++) {
        right_elements[i].style['border'] = '1.5px solid ' + self.rightColor
      }

    },

    getMaxSentenceLength: function(paragraphs) {
      if (paragraphs == '') return 0

      let max_len = 0

      for (let i = 0; i < paragraphs.length; i++) {
        for (let j = 0; j < paragraphs[i]['sentences'].length; j++) {
          max_len = Math.max(max_len, paragraphs[i]['sentences'][j]['words_num'])
        }
      }

      return max_len
    },

    setSentenceWidth: function(paragraphs, scale) {
      if (paragraphs == '') return 0

      for (let i = 0; i < paragraphs.length; i++) {
        for (let j = 0; j < paragraphs[i]['sentences'].length; j++) {
          paragraphs[i]['sentences'][j]['width'] = scale(paragraphs[i]['sentences'][j]['words_num'])
        }
      }
    },



    removeHilight: function() {

      let self = this

      let elements = document.getElementsByClassName(self.highlightedEntity)

      for (let i = 0; i < elements.length; i++) {
        elements[i].style['border'] = ''
      }

    },
    process: function(paragraphs_segments, type) {
      let self = this
      let color = Global.source2Color

      // console.log(source, color)
      paragraphs_segments.forEach(paragraph => {
        paragraph.forEach(sentence => {
          sentence.forEach(segment => {
            // segment[0] = segment[0].trim()
            let t_c = 'text_class'
            if (self.h_types.indexOf(segment[1]) >= 0) {
              t_c = segment[0].replace(/[^a-zA-Z ]/g, "")
            }

            t_c = '#' + t_c.replace(' ', '')

            segment.push(t_c)

            let c_obj = {}
            c_obj[segment[1]] = true
            c_obj[t_c] = true
            segment.push(c_obj)
          })
        })
      })

      let new_p_s = []

      for (let i = 0; i < paragraphs_segments.length; i++) {
        let paragraph = { 'sentence_num': 0, 'sentences': [], 'id': type + '_p' + i }
        for (let j = 0; j < paragraphs_segments[i].length; j++) {
          let sentence = { 'words_num': 0, 'id': type + '_p' + i + '_s' + j, 'shown': false }
          sentence['segments'] = paragraphs_segments[i][j]
          sentence['segments'].forEach(d => {
            sentence['words_num'] += d[0].split(' ').length
          })
          paragraph['sentences'].push(sentence)
        }

        paragraph['sentence_num'] = paragraph['sentences'].length

        new_p_s.push(paragraph)
      }

      // console.log(new_p_s)
      return new_p_s
      // return paragraphs_segments
    },

    changeTextShow: function() {
      let self = this

      // console.log(self.show_text)

      changeShow(self.source1_paragraphs_segments)
      changeShow(self.source2_paragraphs_segments)

      self.show_all = true

      function changeShow(paragraphs_segments) {
        paragraphs_segments.forEach(paragraph => {
          paragraph['sentences'].forEach(sentence => {
            sentence['shown'] = true
          })
        })
      }

      for (let e in self['entity_shown']) {
        self['entity_shown'][e] = self.show_text
      }

      self.$nextTick(() => {
        self.addMiddleKeywords()
        updateMiddleText(self)
      })
    },

    setBasicInfo: function(article, source) {
      let self = this

      const formatTime = d3.timeFormat("%Y-%m-%d %H:%M:%S")

      if (article[1] == 'cnn') {
        self[source + '_color'] = Global.divergingWordColor(1)
      } else {

        self[source + '_color'] = Global.divergingWordColor(0)
      }

      if (article[1] == 'cnn') {
        self[source] = 'CNN'
      } else {
        self[source] = 'Fox News'
      }


      self[source + '_title'] = article[2]
      self[source + '_date'] = formatTime(article[6])

      // 


      // let paragraphs = article[3].split('\n')

      // self[source + '_paragraphs'] = paragraphs.filter(d => {
      //   return d.length > 2
      // })
    },

    goBackMap: function() {
      this.$store.state.goBackMap = Math.random()
    }

    // buildView: function() {
    //   // https://towardsdatascience.com/explorations-in-named-entity-recognition-and-was-eleanor-roosevelt-right-671271117218
    //   // NER的分类
    //   // 
    //   // 0, id, 1: source, '2': title, 3: 'content', '4': entity, '5': keywords, '6': date
    //   let self = this

    //   // self.leftColor = Global.source2Color
    //   self.leftColor = Global.divergingColor(0)

    //   if (Global.comparedArticles[0][1] == 'cnn') {
    //     // self.leftColor = Global.source1Color
    //     self.leftColor = Global.divergingColor(1)
    //   }

    //   // self.rightColor = Global.source2Color
    //   self.rightColor = Global.divergingColor(0)

    //   if (Global.comparedArticles[1][1] == 'cnn') {
    //     // self.rightColor = Global.source1Color
    //     self.rightColor = Global.divergingColor(1)
    //   }


    //   self.setBasicInfo(Global.comparedArticles[0], 'source1')
    //   self.setBasicInfo(Global.comparedArticles[1], 'source2')

    //   let paramsObj = { 'article_ids': [Global.comparedArticles[0][0], Global.comparedArticles[1][0]] }
    //   let Url = 'compareTwoArticles'
    //   CommunicateWithServer('get', paramsObj, Url, data => {
    //     console.log(data)
    //     self.source1_paragraphs_segments = self.process(data['article_segements'][0], Global.comparedArticles[0][1])
    //     self.source2_paragraphs_segments = self.process(data['article_segements'][1], Global.comparedArticles[1][1])
    //   })

    // },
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

#compare_view {
  position: absolute;
  top: 25px;
  bottom: 40px;
  width: 100%;
  /*height: 100%;*/
  overflow-y: auto;
  overflow-x: hidden;
}

#compare_canvas {
  position: absolute;
  top: 25px;
  width: 100%;
}

#compare_control {
  position: absolute;
  bottom: 0px;
  height: 40px;
  width: 100%;
  background-color: 'yellow';
}


.article_view {
  padding: 5px 5px 5px 5px;
  position: absolute;
  width: 100%;
  height: 100%;

}

.article_head {
  position: absolute;
  font-size: 0.9rem;
  font-weight: bold;
  top: 0px;
  height: 120px;
  border: 1px solid #eee;
  padding: 2px 2px 2px 2px;
}

.article_content {
  font-size: 0.8rem;
  position: absolute;
  top: 140px;
}

#left_article {
  position: absolute;
  left: 10px;
  top: 10px;
  width: calc(43%);
  /*bottom: 10px;*/
  text-align: right;
  /*overflow-y: auto;*/
}

#right_article {
  position: absolute;
  top: 10px;
  left: calc(55%);
  width: 43%;
  /*width: calc(45% - 20px);*/
  /*top: 10px;*/
  /*bottom: 10px;*/
  text-align: left;
  /*overflow-y: auto;*/
}

div.sentence {
  padding: 0px 0px 0px 0px !important;
  /*line-height: 0px;*/
  overflow: hidden;
  border-top: 0.5px solid #eee;
  /*border-bottom: 0.5px solid #eee;*/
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



/*location*/
.GPE {
  background-color: #cab2d6;
}

.LOC {
  background-color: #cab2d6;
}

/*gree*/
.PERSON {
  background-color: #b2df8a;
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
