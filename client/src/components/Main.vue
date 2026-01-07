<template>
  <div id="main">
    <div style="position:absolute;width:100%;">
      <b-navbar toggleable="md" style="background-color: #0c233e !important; font-family: Roboto !important;" variant="info">
        <b-navbar-toggle target="nav_collapse">
        </b-navbar-toggle>
        <b-navbar-brand href="#">
          B-Map
        </b-navbar-brand>
        <b-navbar-nav>
          <b-nav-item-dropdown left>
            <template slot="button-content">
              Data
            </template>
            <b-dropdown-item v-for="file in filelist" :key="file" @click="readData(file)">{{ file }}
            </b-dropdown-item>
          </b-nav-item-dropdown>
        </b-navbar-nav>
        <b-navbar-nav style="margin-left: 20px;">
          <b-nav-text> {{ source1 }}: {{ source1_num }}</b-nav-text>
          <b-nav-text> {{ source2 }}: {{ source2_num }} </b-nav-text>
        </b-navbar-nav>
      </b-navbar>
    </div>
    <div style="position: absolute; top: -500px">
      <svg>
        <defs>
          <filter id="whiteOutlineEffect">
            <feMorphology in="SourceAlpha" result="DILATED" operator="dilate" radius="0.8"></feMorphology>
            <feFlood flood-color="#222222" flood-opacity="1" result="PINK"></feFlood>
            <feComposite in="PINK" in2="DILATED" operator="in" result="OUTLINE"></feComposite>
            <feMerge>
              <feMergeNode in="OUTLINE" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        <defs>
          <filter id="dropshadow" x="-40%" y="-40%" width="180%" height="180%" filterUnits="userSpaceOnUse">
            <feGaussianBlur in="SourceAlpha" stdDeviation="3" /> <!-- stdDeviation is how much to blur -->
            <feOffset dx="5" dy="5" result="offsetblur" />
            <feOffset dx="-5" dy="-5" result="offsetblur" />
            <feMerge>
              <feMergeNode />
              <feMergeNode in="SourceGraphic" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        <defs>
          <pattern id="cu_stripe1" patternUnits="userSpaceOnUse" width="30" height="30">
            <line x1="0" y1="0" x2="30" y2="30" stroke="#aaaaaa" stroke-width="0.5" />
          </pattern>
        </defs>
        <defs>
          <pattern id="cu_stripe2" patternUnits="userSpaceOnUse" width="30" height="30">
            <line x1="0" y1="30" x2="30" y2="0" stroke="#dddddd" stroke-width="0.5" />
          </pattern>
        </defs>
        <defs>
          <pattern id="stripe1" patternUnits="userSpaceOnUse" width="5" height="5">
            <line x1="0" y1="0" x2="8" y2="8" stroke="#222222" stroke-width="0.5" />
          </pattern>
        </defs>
        <defs>
          <pattern id="stripe2" patternUnits="userSpaceOnUse" width="5" height="5">
            <line x1="0" y1="5" x2="5" y2="0" stroke="#222222" stroke-width="0.5" />
          </pattern>
        </defs>
        <defs>
        </defs>
        <filter id='areashadow' color-interpolation-filters="sRGB">
          <feDropShadow dx="0" dy="0" stdDeviation="3" flood-opacity="0.8" />
        </filter>
      </svg>
    </div>
    <div id="system_view">
      <loading :active="isLoading" :can-cancel="true" :is-full-page="fullPage" :color='iconColor'></loading>
      <div id="top_left" v-show="show_map_view">
        <!--   <div id="control_view">
          <Control> </Control>
        </div>
 -->
        <div id='time_view'>
          <Timeline> </Timeline>
        </div>
      </div>
      <div id='topic_view' v-show="show_map_view">
        <TopicView> </TopicView>
      </div>
      <div id='article_table' v-show="show_compare_view">
        <ArticleTable />
      </div>
      <div id="map_view" v-show="show_map_view">
        <Overview> </Overview>
      </div>
      <div id="article_comparison_view" v-show="show_compare_view">
        <ArticleCompare>
        </ArticleCompare>
      </div>
      <div id='entity_view'>
        <ListCompare>
        </ListCompare>
      </div>
    </div>
    <!-- <div id="page2">
      <div id='article_table'>
        <ArticleTable />
      </div>
      <div id='article_comparison_view'>
        <ArticleCompare>
        </ArticleCompare>
      </div>
    </div> -->
  </div>
</template>
<script>
import { mapGetters } from 'vuex'
import Overview from './overview/Overview.vue'

// import Keywords from './keywords/Keywords.vue'

import ListCompare from './listcompare/ListCompare.vue'

import ArticleCompare from './articlecompare/ArticleCompare.vue'

import ClusterTree from './hierarchy/ClusterTree.vue'

import Timeline from './timeline/Timeline.vue'

import CompareWord from './compareword/CompareWord.vue'

// import Projection from './analysis/Projection.vue'

import Control from './control/Control.vue'

import Matrix from './matrix/Matrix.vue'

import TopicView from './topic/TopicView.vue'

import ArticleTable from './detail/articletable/ArticleTable.vue'


import Loading from 'vue-loading-overlay'
import 'vue-loading-overlay/dist/vue-loading.css'

// import { BIconArrowLeftCircle, BIconUpload, BIconPlus, BIconDash } from 'bootstrap-vue'

export default {
  name: 'Main',
  components: { Overview, ListCompare, ArticleCompare, ClusterTree, Timeline, Control, Matrix, CompareWord, Loading, ArticleTable, TopicView },
  data() {
    return {
      source1: '',
      source2: '',
      isLoading: false,
      source1_num: 0,
      source2_num: 0,
      fullPage: true,
      iconColor: '#ccc',
      show_map_view: true,
      show_compare_view: false,
      filelist: ['debate', 'unrest', 'nine1']
    }
  },

  mounted: function() {
    // this.loadData()
    // this.layout_done = false
    // this.readData('xin_nan')
    this.layout_done = true
    this.readData('debate')
  },

  computed: {
    ...mapGetters(['finishMapLoading', 'changeSelectedEntities', 'brushTime', 'selectMedia', 'selectArea', 'selectHexagon', 'goBackMap', 'mouseOverHexagon', 'mouseOutHexagon', 'mouseOverTopic', 'mouseOutTopic', 'selectTopic']),
  },

  watch: {
    finishMapLoading: function() {
      console.log('finishMapLoading')
      this.isLoading = false
    },
    changeSelectedEntities: function() {
      let self = this
      // if (Global.selectedEntities.length > 0) {
      //   Global.filteredArticles = self.filterArticlesByEntity()
      //   self.$store.state.filterArticles = Math.random()
      // } else {
      //   Global.filteredArticles = null
      //   self.$store.state.filterArticles = Math.random()
      // Global.mouseAreaStatus = null

      Global.filterSource = 'entity'
      self.filterArticles()

    },

    selectMedia: function() {
      let self = this
      Global.mouseAreaStatus = null
      self.filterArticles()
    },
    brushTime: function() {
      let self = this
      Global.mouseAreaStatus == 'null'
      Global.filterSource = 'timeline'
      self.filterArticles()
    },

    selectArea: function() {
      let self = this
      // Global.mouseAreaStatus = null
      Global.filterSource = 'area'

      self.filterArticles()
    },

    mouseOverTopic: function(argument) {
      let self = this
      Global.filterSource = 'mouseOverTopic'
      self.filterArticlesForMouseOver()
    },

    mouseOutTopic: function(argument) {
      // Global.filteredArticles = null
      Global.filterSource = 'mouseOutTopic'
      this.filterArticles()
    },

    selectTopic: function(argument) {
      Global.filterSource = 'topic'
      this.filterArticles()
    },


    selectHexagon: function() {
      Global.show_map_view = false
      this.show_map_view = false
      this.show_compare_view = true
    },

    goBackMap: function() {
      Global.show_map_view = true
      this.show_map_view = true
      this.show_compare_view = false
      Global.clickedHexagon = false
      this.filterArticles()
    },

    mouseOverHexagon: function() {
      console.log('mouseOverHexagon')
      Global.filterSource = 'hexagon'
      this.$store.state.filterArticles = Math.random()
    },
    mouseOutHexagon: function() {
      Global.filterSource = 'hexagon'
      this.filterArticles()
    }
  },
  methods: {

    readData: function(file) {
      let self = this
      let Url = 'getData'

      Global.data_name = file

      if (file == 'debate') {
        Global.source1name = 'cnn'
        Global.source2name = 'foxnews'

        self.source1 = 'CNN'
        self.source2 = 'Fox News'

        Global.source1 = 'CNN'
        Global.source2 = 'Fox News'
      }

      if (file == 'unrest') {
        Global.source1name = 'dailymail'
        Global.source2name = 'tass'
        self.source1 = 'Daily Mail'
        self.source2 = 'TASS'
        Global.source1 = 'Daily Mail'
        Global.source2 = 'TASS'
      }

      if (file == 'xin_peng') {
        Global.source1name = '新京报'
        Global.source2name = '澎湃新闻'
        self.source1 = '新京报'
        self.source2 = '澎湃新闻'
        Global.source1 = '新京报'
        Global.source2 = '澎湃新闻'
      }

      if (file == 'xin_nan') {
        Global.source1name = '新京报'
        Global.source2name = '南方周末'
        self.source1 = '新京报'
        self.source2 = '南方周末'
        Global.source1 = '新京报'
        Global.source2 = '南方周末'
      }


      if (file == 'nine1') {
        Global.source1name = 'ettoday'
        Global.source2name = 'tvbs'
        self.source1 = 'ETtoday'
        self.source2 = 'TVBS'
        Global.source1 = 'ETtoday'
        Global.source2 = 'TVBS'
      }

      Global.bar_height = $('#main').height() / 100




      Global.show_map_view = true
      Global.clickedHexagon = false

      Global.thre_sim = 5


      Global.selectedMedia = { '1': true, '2': true }
      // let Url = 'getCapitolData'

      // let paramsObj = { 'source1': 'Homeland Illumination', 'source2': 'Kronos Star' }
      // 

      Global.selectedEntities = []
      Global.id2sentences = {}

      Global.regionColorShown = true

      Global.id2words = {} // 过滤后，文章显示的关键词

      let paramsObj = { 'data_name': file }
      // 
      if (this.layout_done) {
        d3.json('static/' + file + '/layout.json').then(d => {
          console.log(d)
          Global.map_node2hexagon = d['nodeid2index']
          Global.topicNodePos = d['topic_pos']
          getData()
        })
      } else {
        getData()
      }

      function getData() {
        CommunicateWithServer('get', paramsObj, Url, data => {
          // data = JSON.parse(data)
          console.log('Received data:', data)

          // 验证数据是否有效
          if (!data || typeof data !== 'object') {
            console.error('Invalid data received from server:', data)
            alert('数据加载失败：服务器返回无效数据。请检查后端服务是否正常运行。')
            self.isLoading = false
            return
          }

          // 检查必需的字段
          if (!data['tree'] || !data['topics_info'] || !data['entities'] || !data['articles']) {
            console.error('Missing required data fields:', {
              hasTree: !!data['tree'],
              hasTopicsInfo: !!data['topics_info'],
              hasEntities: !!data['entities'],
              hasArticles: !!data['articles']
            })
            alert('数据加载失败：缺少必需的数据字段。请检查后端数据处理是否正常。')
            self.isLoading = false
            return
          }

          try {
            Global.hTree = data['tree']
            Global.topicsInfo = data['topics_info']
            Global.entitiesInfo = data['entities']
            Global.id2entities = data['id2entities'] || {}
            Global.id2words = data['id2words'] || {}
            Global.id2sentences_words = data['id2sentences_words'] || {}

            Global.sentenceType = data['sentence_type'] || {}

            if (Global.topicsInfo && Global.topicsInfo['topics_keywords']) {
              Global.topic_num = Global.topicsInfo['topics_keywords'].length
            } else {
              Global.topic_num = 0
            }

            Global.keys = data['articles']['keys']

            self.init()

            Global.articleDetails = {}
            Global.articleIds = []

            // # keys = ['id', date', 'source', 'headline', 'content', 'url']
            Global.dateIndex = Global.keys.indexOf('date')
            Global.sourceIndex = Global.keys.indexOf('source')
            Global.contentIndex = Global.keys.indexOf('content')
            Global.titleIndex = Global.keys.indexOf('headline')
            
            if (data['articles']['news'] && Array.isArray(data['articles']['news'])) {
              data['articles']['news'].forEach(article => {
                Global.articleDetails[article[0]] = article
                Global.articleIds.push(article[0])
              })
            }

            self.processTree(Global.hTree)

            Global.timeInfoData = data['time_info'] || {}


          if (Global.data_name == 'nine1' || Global.data_name == 'xin_peng' || Global.data_name == 'xin_nan') {
            let parseTime = d3.timeParse('%Y-%m-%d %H:%M:%S')

            for (let id in Global.articleDetails) {
              Global.id2sentences[id] = []
              Global.articleDetails[id][Global.dateIndex] = parseTime(Global.articleDetails[id][Global.dateIndex].split('+')[0])
            }


          } else {
            let parseTime = d3.timeParse("%d-%b-%Y %H:%M%p")
            for (let id in Global.articleDetails) {
              Global.id2sentences[id] = []
              if (Global.articleDetails[id][Global.dateIndex]) {
                Global.articleDetails[id][Global.dateIndex] = parseTime(Global.articleDetails[id][Global.dateIndex])
              }
            }
          }
          self.$store.state.getTwoNewsMeida = Math.random()
          } catch (error) {
            console.error('Error processing data:', error)
            alert('数据处理失败：' + error.message + '。请检查控制台获取详细信息。')
            self.isLoading = false
          }
        }, error => {
          console.error('Server request failed:', error)
          alert('数据加载失败：无法连接到服务器或服务器返回错误。请检查后端服务是否正常运行。')
          self.isLoading = false
        })
      }
    },

    init: function() {

      // let color1Scale = d3.scaleLinear().domain([0, 1]).range(['#edecdb', '#006ca8'])
      // let color2Scale = d3.scaleLinear().domain([0, 1]).range(['#edecdb', '#c91b17']) // 红色


      let color1WordScale = d3.scaleLinear().domain([0.5, 1]).range(['#edecdb', 'rgb(47, 134, 178)']) // 0.8,依据以上的color1Scale(0.8)

      let color1RegionScale = d3.scaleLinear().domain([0.5, 1]).range(['#edecdb', 'rgb(71, 146, 183)']) // 0.7

      let color2WordScale = d3.scaleLinear().domain([0.5, 1]).range(['#edecdb', 'rgb(208, 69, 62)']) // 0.8
      let color2RegionScale = d3.scaleLinear().domain([0.5, 1]).range(['#edecdb', 'rgb(212, 90, 82)']) // 0.7

      Global.color1WordScale = color1WordScale
      Global.color2WordScale = color2WordScale

      Global.color1RegionScale = color1RegionScale
      Global.color2RegionScale = color2RegionScale

      Global.selectedTopic = null

      let colors = d3.schemePaired // 除了灰色系别，但是颜色成对出现，邻近，有歧义

      let new_colors1 = []
      let new_colors2 = []

      for (let i = 0; i < colors.length; i++) {
        if (i % 2) {
          new_colors1.push(colors[i])
        } else {
          new_colors2.push(colors[i])
        }
      }

      Global.topicColorScale = d3.scaleOrdinal(new_colors1.concat(new_colors2))


      // Global.source1Color = color1WordScale(0.8)
      // Global.source2Color = color2WordScale(0.8)
      // 
      Global.source1Color = '#bbb'
      Global.source2Color = '#ddd'
      Global.lineColor = '#cccccc'

      Global.id2treeNode = {}
      Global.depthNodesArray = [] // 不同深度的节点，包含的叶子数组

      Global.max_article_num = 0

      Global.blank_color = '#eee'


      let d_topics = Global.topicsInfo['documents_topics']
      let id2topics = {}

      d_topics.forEach(d => {
        let topics = d.topics.map(d => {
          return [d[0], +d[1]]
        })
        topics.sort((a, b) => {
          return b[1] - a[1]
        })
        id2topics[d.id] = topics
      })

      Global.id2topics = id2topics


      let all_entity_fre = {}


      calEntityFre(Global.entitiesInfo[Global.source1name], 'PERSON')
      calEntityFre(Global.entitiesInfo[Global.source2name], 'PERSON')
      calEntityFre(Global.entitiesInfo[Global.source2name], 'KEYWORDS')
      calEntityFre(Global.entitiesInfo[Global.source2name], 'KEYWORDS')

      function calEntityFre(info, key) {
        info[key].forEach(d => {
          if (all_entity_fre[d[0]] == undefined) {
            all_entity_fre[d[0]] = 0
          }
          all_entity_fre[d[0]] += d[1]
        })
      }

      Global.all_entity_fre = all_entity_fre


      // Global.biasColorScale = d3.scaleLinear().domain([0, 45, 90, 180]).range([d3.interpolateGreys(0.1), d3.interpolateGreys(0.3), d3.interpolateGreys(0.4), d3.interpolateGreys(0.8)])

      // Global.contentSimilarityColorScale = d3.scaleLinear().domain([0.7, 1]).range([d3.interpolateGreys(0.1), d3.interpolateGreys(0.8)])
      // 
      // 用棕色
      // Global.biasColorScale = d3.scaleLinear().domain([0, 45, 90, 180]).range([d3.interpolateBrBG(0.4), d3.interpolateBrBG(0.3), d3.interpolateBrBG(0.2), d3.interpolateBrBG(0)])

      // Global.contentSimilarityColorScale = d3.scaleLinear().domain([0.7, 1]).range([d3.interpolateBrBG(0.4), d3.interpolateBrBG(0)])

      // let jcdColorScale = d3.scaleLinear().domain([0, 0.2]).range([d3.interpolateBrBG(0.4), d3.interpolateBrBG(0)])

      // Global.jaccardSimilarityColorScale = function(v) {
      //   if (v == 0) return 'white'
      //   else return jcdColorScale(v)
      // }


      // Global.jaccardSimilarityColorScale = d3.scaleLinear().domain([0, 0.2]).range([d3.interpolateGreys(0.1), d3.interpolateGreys(0.8)])





      // Global.biasColorScale = d3.scaleLinear().domain([0, 45, 90, 180]).range([d3.interpolateGreens(0.1), d3.interpolateGreens(0.3), d3.interpolateGreens(0.4), d3.interpolateGreens(0.8)])


      // let divergingRegionColor = function(a) {
      //   // source 1 比例, cnn
      //   if (a < 0.5) {
      //     return color2RegionScale(1 - a)
      //   } else {
      //     return color1RegionScale(a)
      //   }
      // } // region 的颜色要比词淡一点

      // let divergingWordColor = function(a) {
      //   // source 1 比例, cnn
      //   if (a < 0.5) {
      //     return color2WordScale(1 - a)
      //   } else {
      //     return color1WordScale(a)
      //   }
      // }


      // Global.divergingRegionColor = divergingRegionColor

      // Global.divergingWordColor = divergingWordColor
    },

    processTree: function(tree) {

      // node['uncertainty']
      Global.treeDepth = 0

      let self = this


      // console.log('????')

      goTree(tree, null, 0)


      function goTree(node, pid, depth) {
        // console.log(node)
        node['depth'] = depth
        node['pid'] = pid
        node['article_num'] = node['articles'].length
        node['source1_num'] = node['articles'].filter(d => {
          // console.log()
          return Global.articleDetails[d][Global.sourceIndex] == Global.source1name
        }).length
        node['source2_num'] = node['articles'].filter(d => {
          return Global.articleDetails[d][Global.sourceIndex] == Global.source2name
        }).length

        if (node['children'] != undefined) {
          for (let child of node['children']) {
            goTree(child, node['id'], depth + 1)
          }
        }
      }



      self.source1_num = tree['source1_num']
      self.source2_num = tree['source2_num']


      // self.sortLeafNodes(tree)

      // Global.current_shown_level = 1

    },

    // 对节点包含的六边形进行排序
    sortLeafNodes: function(node) {
      let self = this
      node['leaf_nodes'].sort((a, b) => {
        return -1 * Global.id2treeNode[a].vector_similarity + Global.id2treeNode[b].vector_similarity
      })

      if (node['children'] != undefined) {
        for (let child of node['children']) {
          self.sortLeafNodes(child)
        }
      }

    },

    processTree2: function(tree) {
      let self = this

      Global.depthNodesArray = d3.range(Global.treeDepth + 1).map(d => [])

      goTree(tree)

      function goTree(node) {
        Global.depthNodesArray[node.depth].push({ 'root_node': node.id, 'leaf_nodes': node['leaf_nodes'] })
        if (node['children'] != undefined) {
          for (let child of node['children']) {
            goTree(child)
          }
        }
      }

    },


    judgeArticleType: function(array, type) {
      let num = 0

      // console.log(array)

      for (let i = 0; i < array.length; i++) {
        if (type == 'source2') {
          if (array[i] >= Global[Global['source1']]['articles'].length) {
            num++
          }
        } else {
          if (array[i] < Global[Global['source1']]['articles'].length) {
            num++
          }
        }
      }
      return num

      // process: function() {
      //   Global.alldata.forEach(d => {
      //     d.articles.forEach(a => {
      //       let pos_2 = []
      //       let pos = a.pos
      //       for (let i = 0; i < pos.length; i++) {
      //         if (pos[i] != '') {
      //           pos_2.push(+pos[i])
      //         }
      //       }
      //       a.pos = pos_2
      //     })
      //   })
      // }
    },

    filterArticlesForMouseOver: function() {
      let self = this

      let filteredArticles = Global.articleIds

      if (Global.mouseOverTopic != null) {
        // 主要topic的六边形节点
        // let nodes = Global.articleNodes.filter(d => {
        //   return d.keyTopic == Global.mouseOverTopic
        // })
        // let articles = []
        // nodes.forEach(d => {
        //   articles = articles.concat(d.articles)
        // })

        // Global.filteredArticles = articles.map(d => {
        //   return Global.articleDetails[d]
        // })
        // console.log('mouseover topic', Global.mouseOverTopic)
        filteredArticles = filteredArticles.filter(d => {
          return Global.id2topics[d][0][0] == Global.mouseOverTopic
        })
        // console.log(filteredArticles)
        Global.filteredArticles = filteredArticles.map(d => {
          return Global.articleDetails[d]
        })

        Global.map_source1_num = 0
        Global.map_source2_num = 0

        Global.filteredArticles.forEach(d => {
          if (d[Global.sourceIndex] == Global.source1name) {
            Global.map_source1_num += 1
          } else {
            Global.map_source2_num += 1
          }
        })

        self.$store.state.filterArticles = Math.random()
      }

    },

    filterArticles: function() {
      let self = this

      let filteredArticles = Global.articleIds

      if (Global.selectedTopic != null) {
        filteredArticles = filteredArticles.filter(d => {
          return Global.id2topics[d][0][0] == Global.selectedTopic
        })
      }

      if (Global.selectedEntities.length > 0) {
        let articles = []
        for (let i = 0; i < filteredArticles.length; i++) {
          let words = Global.id2words[filteredArticles[i]]
          let entities = Global.id2entities[filteredArticles[i]].map(d => d[0])
          let tag = true
          for (let entity_type of Global.selectedEntities) {
            let entity = entity_type.split('_')[0]
            let type = entity_type.split('_')[1]
            if (type == 'Keyword') {
              if (words.indexOf(entity) < 0) {
                tag = false
                break
              }
            } else {
              if (entities.indexOf(entity) < 0) {
                tag = false
                break
              }
            }
          }
          if (tag) {
            articles.push(filteredArticles[i])
          }
        }
        filteredArticles = articles
      }


      if (Global.brushedTimeRange != null) {
        filteredArticles = filteredArticles.filter(d => {
          return Global.articleDetails[d][Global.dateIndex] < Global.brushedTimeRange[1] && Global.articleDetails[d][Global.dateIndex] >= Global.brushedTimeRange[0]
        })
      }

      if (filteredArticles.length == Global.articleIds.length) {
        Global.filteredArticles = null
      } else {
        Global.filteredArticles = filteredArticles.map(d => {
          return Global.articleDetails[d]
        })
      }

      if (Global.filteredArticles != null) {
        Global.map_source1_num = 0
        Global.map_source2_num = 0

        Global.filteredArticles.forEach(d => {
          if (d[Global.sourceIndex] == Global.source1name) {
            Global.map_source1_num += 1
          } else {
            Global.map_source2_num += 1
          }
        })
      } else {
        Global.map_source1_num = self.source1_num
        Global.map_source2_num = self.source2_num
      }


      self.$store.state.filterArticles = Math.random()



    },

    filterArticles_2: function() {
      let self = this
      let filtered_articles = []
      let articles = []

      let filtered = false

      if (Global.filteredArticlesFromArea != null && Global.filteredArticlesFromArea != undefined) {
        articles = Global.filteredArticlesFromArea.map(d => {
          return Global.articleDetails[d]
        })
        filtered = true
        Global.filteredArticles = articles
        Global.filteredArticlesFromArea = null

      } else {

        for (let id in Global.articleDetails) {
          Global.id2sentences[id] = []
          articles.push(Global.articleDetails[id])
        }
      }
      // console.log(articles.length)

      if (!Global.selectedMedia['1']) {
        filtered = true
        articles = articles.filter(d => {
          return d[1] != Global.source1name
        })
      }

      if (!Global.selectedMedia['2']) {
        filtered = true
        articles = articles.filter(d => {
          return d[1] != Global.source2name
        })
      }


      if (Global.brushedTimeRange != null) {
        filtered = true
        articles = articles.filter(d => {
          return d[6] < Global.brushedTimeRange[1] && d[6] >= Global.brushedTimeRange[0]
        })
      }
      console.log('fitler', articles.length)

      if (Global.selectedEntities.length > 0) {
        Global.entitySet = new Set()

        for (let entity_type of Global.selectedEntities) {

          let entity = entity_type.split('_')[0]
          let type = entity_type.split('_')[1]

          if (type != 'Keyword') {
            entitySet.add(entity)
          }
        }

        filtered = true
        // id, source, headline, content, entity, words, date, word_sentences
        // 只保留包含实体的sentence
        for (let i = 0; i < articles.length; i++) {
          let sentences = articles[i][3]
          let word_sentences = articles[i][7]
          let entities = articles[i][4]
          let id = articles[i][0]
          let tag = true
          for (let entity_type of Global.selectedEntities) {

            let entity = entity_type.split('_')[0]
            let type = entity_type.split('_')[1]

            if (type == 'Keyword') {
              let ins = false
              for (let j = 0; j < sentences.length; j++) {
                let s = sentences[j].toLowerCase()
                if (s.indexOf(entity) >= 0) {
                  ins = true
                  Global.id2sentences[id].push(word_sentences[j])
                }
              }
              if (!ins) {
                tag = false
                break
              }
            } else {
              if (entities[type].indexOf(entity) < 0) {
                tag = false
                break
              } else {
                for (let j = 0; j < sentences.length; j++) {
                  let s = sentences[j].toLowerCase()
                  if (s.indexOf(entity) >= 0) {
                    Global.id2sentences[id].push(word_sentences[j])
                  }
                }
              }
            }
          }

          if (tag) {
            filtered_articles.push(articles[i])
          }

        }

        Global.filteredArticles = filtered_articles
      } else {
        Global.filteredArticles = articles
      }


      if (!filtered) {
        Global.filteredArticles = null
      }

      self.filterProcess()

    },

    // filterProcess: function() {

    //   let self = this

    //   if (Global.filteredArticles != null) {
    //     Global.filteredArticlesSet = new Set(Global.filteredArticles.map(d => d[0]))

    //     Global.fitleredSource1Num = 0
    //     Global.fitleredSource2Num = 0

    //     Global.filteredArticles.forEach(d => {
    //       if (d[1] == Global.source1name) {
    //         Global.fitleredSource1Num += 1
    //       } else {
    //         Global.fitleredSource2Num += 1
    //       }
    //       if (Global.selectedEntities.length > 0) {
    //         Global.id2words[d[0]] = extractWordsFromSentences2(d[0])
    //       } else {
    //         Global.id2words[d[0]] = d[5]
    //       }
    //     })
    //   }


    //   function extractWordsFromSentences2(id) {
    //     let words = []
    //     let sentences = Global.id2sentences[id]

    //     for (let s of sentences) {
    //       for (let entity_type of Global.selectedEntities) {

    //         let entity = entity_type.split('_')[0]
    //         let type = entity_type.split('_')[1]
    //         if (type == 'Person' || 'Location') {
    //           // 人名字有空格
    //           s = s.replaceAll(entity, '')
    //         } else {
    //           if (type == 'Keyword') {
    //             s = s.replaceAll(entity, '')
    //           }
    //           // 选中的实体，不需要在地图上出现
    //         }
    //       }
    //       // for (let entity_type of Global.selectedEntities) {
    //       //   let entity = entity_type.split('_')[0]
    //       //   let type = entity_type.split('_')[1]
    //       //   if (type != 'Person') {
    //       //     // 人名字有空格
    //       //     s = s.replaceAll(entity, '') // 会把coronvirus, us去掉...
    //       //   }
    //       // }


    //       words = words.concat(removeStopwords(s.split(' ')))
    //     }
    //     return words
    //   }


    //   self.$store.state.filterArticles = Math.random()
    // }
  }
}

</script>
<style>
#main {
  position: absolute;
  width: 100%;
  height: 100%;
  overflow-y: hidden;
  overflow-x: hidden;
  font-family: Roboto;
}

#analysis_view {
  position: absolute;
  left: 10px;
  top: calc(30px + 10px);
  /*width: calc(100% - 0px);*/
  right: 10px;
  bottom: 10px;
}

#system_view {
  position: absolute;
  /*top: 110%;*/
  top: calc(30px + 10px);
  left: 10px;

  right: 10px;
  bottom: 10px;
}

#top_left {
  position: absolute;
  left: 0%;
  top: 0px;
  width: calc(25% - 10px);
  height: 45%;
}


#time_view {
  position: absolute;
  left: 0px;
  /*  left: calc(15%);*/
  /*width: calc(20% - 10px);*/
  width: 100%;
  top: 0px;
  /*height: 45%;*/

  height: 100%;
  /*background-color: gray;*/
  border: 1px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}


#entity_view {
  position: absolute;
  left: 0px;
  width: calc(40% - 10px);
  top: calc(45% + 10px);
  bottom: 0px;
  /*background-color: gray;*/
  border: 1px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}

#article_comparison_view {
  position: absolute;
  left: calc(25%);
  width: 75%;
  height: 100%;
  border: 1px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}


#map_view {
  position: absolute;
  /*left: calc(15% + 10px);*/
  left: 40%;
  top: 0px;
  width: 60%;
  height: 100%;
  /*background-color: gray;*/
  border: 0.5px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}

#topic_view {
  position: absolute;
  left: 25%;
  top: 0px;
  width: calc(15% - 10px);
  height: 45%;
  border: 1px solid #eee;
  border-radius: 3px;
}





#control_view {
  position: absolute;
  /*left: 0px;*/
  /*left: 20%;*/
  left: calc(55% + 10px);
  width: calc(45% - 10px);
  /*width: calc(15% - 10px);*/
  top: 0px;
  /*height: 45%;*/
  height: 100%;
  /*background-color: gray;*/
  border: 1px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}

#page2 {
  position: absolute;
  /*top: 110%;*/
  top: calc(30px + 10px);
  left: calc(0px + 100%);
  width: calc(100% - 20px);
  bottom: 10px;
}

#article_table {
  position: absolute;
  left: 0%;
  top: 0px;
  width: calc(25% - 10px);
  height: 45%;
  border: 1px solid #eee;
  border-radius: 3px;
}



#matrix_view {
  position: absolute;
  left: 0px;
  width: 30%;
  height: 50%;
  border: 1px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/

}



#compareword_view {
  position: absolute;
  left: 0px;
  width: 30%;
  top: calc(50% + 10px);
  bottom: 0px;

  border: 1px solid #eee;
  border-radius: 3px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}




.view_header {
  position: absolute;
  top: 0px;
  width: 100%;
  height: 25px;
  font-size: 1rem;
  font-weight: 600;
  color: #888;
  padding-left: 5px;
  background: rgba(250, 250, 250, 1);
  text-align: left;
  font-family: Roboto;
  border-bottom: 0.5px solid #eee;
}




.navbar {
  height: 30px;
}

.navbar-dark .navbar-nav .nav-link {
  color: rgb(255, 255, 255) !important;
}

.navbar-text {
  color: rgb(255, 255, 255) !important;
  margin-left: 2rem;
}

.nav-link {
  color: rgb(255, 255, 255) !important;
}

.navbar-brand {
  color: rgb(255, 255, 255) !important;
  font-family: RedHatDisplay-Bold !important;
  font-size: 1.15rem !important;
}

.bg-info {
  background-color: #888888 !important;
  padding-top: 0 !important;
  padding-bottom: 0 !important;
}



::-webkit-scrollbar {
  width: 4px;
  height: 4px;
}

::-webkit-scrollbar-button {
  background: #ccc
}

::-webkit-scrollbar-track-piece {
  background: #fff
}

::-webkit-scrollbar-thumb {
  background: #eee
}


.dropdown-menu {
  padding-top: 0 !important;
  padding-bottom: 0 !important;
}

.dropdown-menu-left {
  padding-top: 0 !important;
  padding-bottom: 0 !important;
  font-size: 0.8rem !important;
}

</style>
