<template>
  <div id="listcompare">
    <div class="view_header">
      Entity View
      <!--  <div>
        <span v-for="entity in selectedEntities" v-on:click="removeEntity(entity)" style="cursor:pointer">
          {{ entity.split('_')[0] }}
          <span style="margin-left: -5px">
            <i class="el-icon-close"></i>
          </span>
        </span>
      </div> -->
    </div>
    <div style="position:absolute; left: 30%; font-size: 0.8rem; width: 70%">
      <div style="position: absolute; width:10%; left: 0%; top: 2px; color:black">
        <div style="position: absolute; margin-right: 5px">
          top
        </div>
        <div style="margin-left: 20px">
          <span style="border: 1px solid rgb(220, 220, 220); border-radius: 2px; padding: 1px;">
            <select id='setShowNumber' style="border: none; outline: none;
-webkit-tap-highlight-color: rgba(0,0,0,0);">
              <option value="20" selected="selected"> 20 </option>
              <option value="50"> 50 </option>
              <option value="100"> 100 </option>
            </select>
          </span>
        </div>
      </div>
      <!--       <div style="position: absolute; width:20%; left: 40%; top: 2px; color:black">
        <div style="position: absolute; margin-right: 5px">
          sort by
        </div>
        <div style="margin-left: 42px">
          <span style="border: 1px solid rgb(220, 220, 220); border-radius: 2px; padding: 1px;">
            <select id='sortByFunction' style="border: none; outline: none;
-webkit-tap-highlight-color: rgba(0,0,0,0);">
              <option value="number" selected="selected"> number </option>
              <option value="percent"> percent </option>
            </select>
          </span>
        </div>
      </div> -->
    </div>
    <EachTypeCompare v-for="array in type_array" :array_info='array' :key='array.type'> </EachTypeCompare>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';
import EachTypeCompare from './EachTypeCompare.vue'

export default {
  name: 'ListCompare',
  data() {
    return {
      'type_array': [],
      'div_id': '#listcompare',
      'selectedEntities': [],
      'words_fre': {}
    }
  },

  components: { EachTypeCompare },

  computed: {
    ...mapGetters(['getTwoNewsMeida', 'selectEntity', 'filterArticles', 'selectWordOnMap', 'refreshView', 'selectHexagon', 'goBackMap']),
  },

  mounted: function() {
    if (Global.hTree != undefined) {
      this.process()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      this.process()
    },
    selectEntity: function() {
      let self = this
      self.selectedEntities = Global.selectedEntities
      self.$store.state.changeSelectedEntities = Math.random()
    },
    filterArticles: function() {
      let self = this
      if (Global.filteredArticles != null) {
        self.processArticles(Global.filteredArticles)
      } else {
        this.process()
      }
    },

    goBackMap: function() {
      let self = this
      if (Global.filteredArticles != null) {
        self.processArticles(Global.filteredArticles)
      } else {
        this.process()
      }
    },

    selectHexagon: function() {
      let self = this

      // let articles = Global.selectedHexagonArticles.map(d => {
      //   return Global.articleDetails[d]
      // })

      self.processArticles(Global.selectedHexagonArticles)

    },

    refreshView: function() {
      Global.filteredArticles = null
      Global.selectedEntities = []
      this.process()
    },
    selectWordOnMap: function() {
      let self = this
      let type = 'Keyword'
      Global.selectedEntities = []
      Global.selectedEntities.push(Global.selectedWord + '_' + type)

      self.$store.state.selectEntity = Math.random()
    }
  },
  methods: {
    process: function() {

      let self = this

      let type_array = []



      let person_array = self.getEntityArray('PERSON')

      type_array.push({ 'type': 'Person', 'array': person_array })

      console.log('person_array: ', person_array)

      let loc_array = self.getEntityArray('GPE')

      type_array.push({ 'type': 'Location', 'array': loc_array })

      let keywords_array = self.getEntityArray('KEYWORDS')

      type_array.push({ 'type': 'Keyword', 'array': keywords_array })


      self.updateView(type_array)


      // console.log('loc_array: ', loc_array)


    },

    updateView: function(type_array) {
      let self = this
      let width = $('#listcompare').width(),
        height = $('#listcompare').height()

      let space = 0
      let array_length = type_array.length

      let w = (width - (array_length - 1) * space) / array_length

      for (let i = 0; i < type_array.length; i++) {
        type_array[i]['style'] = {
          'position': 'relative',
          'width': w,
          'height': height,
          'left': w * i + i * space,
        }

        type_array[i]['type'] = type_array[i]['type'] + '_' + Math.floor(Math.random() * 100000000)

        type_array[i]['f_max_entity_frequency'] = d3.max(type_array[i]['array'], b => {
          return Math.max(b['f_source1num'], b['f_source2num'])
        })

        type_array[i]['m_max_entity_frequency'] = d3.max(type_array[i]['array'], b => {
          return Math.max(b['m_source1num'], b['m_source2num'])
        })

      }

      console.log(type_array)
      // $('.list_entity_view').remove()
      this.type_array = type_array
    },

    processArticles: function(articles) {
      // id, source, headline, content, entity, words, date

      let self = this

      let type_array = []

      let person_array = self.getEntityArrayFromArticles('Person', articles)

      type_array.push({ 'type': 'Person', 'array': person_array })

      // console.log('person_array: ', person_array)

      let loc_array = self.getEntityArrayFromArticles('Location', articles)

      type_array.push({ 'type': 'Location', 'array': loc_array })

      let keywords_array = []

      if (Global.selectedEntities.length > 0) {
        keywords_array = self.getKeywordsArrayFromArticles(articles)
      } else {
        keywords_array = self.getKeywordsArrayFromWords(articles)
      }

      // cross filter的时候，同时选择实体和关键词，会不一致


      type_array.push({ 'type': 'Keyword', 'array': keywords_array })

      // console.log(type_array)

      this.type_array = []
      // $('.list_entity_view').remove()

      self.updateView(type_array)

    },



    getEntityArrayFromArticles: function(type, articles) {
      let self = this
      // let articles = Global.filteredArticles
      let entity_dict = {}
      for (let i = 0; i < articles.length; i++) {
        let entities = Array.from(new Set(articles[i][4][type])) // 只统计一次, coverage 
        let key = 'f_source1num'
        if (articles[i][1] == Global.source2name) {
          key = 'f_source2num'
        }
        for (let e of entities) {
          if (entity_dict[e] == undefined) {
            entity_dict[e] = { 'entity': e, 'f_source1num': 0, 'f_source2num': 0 }
          }
          entity_dict[e][key]++
        }
      }

      let entity_array = Object.values(entity_dict)

      entity_array.sort((a, b) => {
        return (b['f_source1num'] + b['f_source2num']) - (a['f_source1num'] + a['f_source2num'])
      })

      entity_array = entity_array.slice(0, 300)
      entity_array = entity_array.filter(d => {
        return d['entity'] != 'us'
      })

      if (Global.mouseAreaStatus == 'over') {
        entity_array.forEach(d => {
          d['m_source1num'] = d['f_source1num']
          d['m_source2num'] = d['f_source2num']
          if (self.words_fre[d['entity']] != undefined) {
            d['f_source1num'] = self.words_fre[d['entity']]['f_source1num']
            d['f_source2num'] = self.words_fre[d['entity']]['f_source2num']
          }
        })
      } else {
        entity_array.forEach(d => {
          self.words_fre[d['entity']] = {}
          self.words_fre[d['entity']]['f_source1num'] = d['f_source1num']
          self.words_fre[d['entity']]['f_source2num'] = d['f_source2num']
        })
      }



      // 原来全局的，entity
      // entity_array.forEach(d => {
      //   d['_source1num'] = Global.wordsFre[d['entity']][1]
      //   d['_source2num'] = Global.wordsFre[d['entity']][2]
      // })



      return entity_array

    },

    getKeywordsArrayFromWords: function(articles) {
      let self = this
      // let articles = Global.filteredArticles
      // id, source, headline, content, entity, words, date
      let word_dict = {}
      for (let i = 0; i < articles.length; i++) {
        let words = Array.from(new Set(articles[i][5])) // 只统计一次, coverage 
        let key = 'f_source1num'
        if (articles[i][1] == Global.source2name) {
          key = 'f_source2num'
        }
        for (let w of words) {
          if (word_dict[w] == undefined) {
            word_dict[w] = { 'entity': w, 'f_source1num': 0, 'f_source2num': 0 }
          }
          word_dict[w][key]++
        }
      }
      let word_array = Object.values(word_dict)

      word_array.sort((a, b) => {
        return (b['f_source1num'] + b['f_source2num']) - (a['f_source1num'] + a['f_source2num'])
      })

      word_array = word_array.slice(0, 300)


      // word_array.forEach(d => {
      //   d['_source1num'] = Global.wordsFre[d['entity']][1]
      //   d['_source2num'] = Global.wordsFre[d['entity']][2]
      // })

      if (Global.mouseAreaStatus == 'over') {
        word_array.forEach(d => {
          d['m_source1num'] = d['f_source1num']
          d['m_source2num'] = d['f_source2num']
          if (self.words_fre[d['entity']] != undefined) {
            d['f_source1num'] = self.words_fre[d['entity']]['f_source1num']
            d['f_source2num'] = self.words_fre[d['entity']]['f_source2num']
          }
        })
      } else {
        word_array.forEach(d => {
          self.words_fre[d['entity']] = {}
          self.words_fre[d['entity']]['f_source1num'] = d['f_source1num']
          self.words_fre[d['entity']]['f_source2num'] = d['f_source2num']
        })
      }

      return word_array
    },



    getKeywordsArrayFromArticles: function(articles) {
      let self = this
      // let articles = Global.filteredArticles
      let word_dict = {}

      function getWords(sentences) {
        let words = []
        for (let s of sentences) {
          // let rs = s
          // for (let entity of Global.selectedEntities) {
          //   let _es = entity.split('_')[0].split(' ')
          //   for (let ess of _es) {
          //     rs = rs.replaceAll(ess, '')
          //   }
          // }
          // let t_w = rs.split(' ')
          let t_w = s.split(' ')
          let _words = Array.from(new Set(removeStopwords(t_w)))
          // console.log(t_w)
          words = words.concat(_words)
          // console.log(words)
        }
        // 如果词出现多次，只计算一次
        return Array.from(new Set(words))
      }
      for (let i = 0; i < articles.length; i++) {
        let words = getWords(Global.id2sentences[articles[i][0]])
        let key = 'f_source1num'
        if (articles[i][1] == Global.source2name) {
          key = 'f_source2num'
        }
        for (let w of words) {
          if (word_dict[w] == undefined) {
            word_dict[w] = { 'entity': w, 'f_source1num': 0, 'f_source2num': 0 }
          }
          word_dict[w][key]++
        }
      }

      let word_array = Object.values(word_dict)




      word_array.sort((a, b) => {
        return (b['f_source1num'] + b['f_source2num']) - (a['f_source1num'] + a['f_source2num'])
      })
      word_array = word_array.slice(0, 300).filter(d => {
        return d['entity'] != 'trump'
      })

      // word_array.forEach(d => {
      //   d['_source1num'] = Global.wordsFre[d['entity']][1]
      //   d['_source2num'] = Global.wordsFre[d['entity']][2]
      // })

      // if (Global.selectedEntities.length == 1 && Global.brushedTimeRange == null) {
      //   if (Global.selectedEntities[0].split('_')[1] == 'Keyword') {
      //     // word_array[0]['source1num'] = word_array[0]['_source1num'] ?? 什么意思
      //     // word_array[0]['source2num'] = word_array[0]['_source2num']
      //     word_array[0]['f_source1num'] = 0
      //     word_array[0]['f_source2num'] = 0
      //   }
      // }


      if (Global.mouseAreaStatus == 'over') {
        word_array.forEach(d => {
          d['m_source1num'] = d['f_source1num']
          d['m_source2num'] = d['f_source2num']
          if (self.words_fre[d['entity']] != undefined) {
            d['f_source1num'] = self.words_fre[d['entity']]['f_source1num']
            d['f_source2num'] = self.words_fre[d['entity']]['f_source2num']
          }
        })
      } else {
        word_array.forEach(d => {
          self.words_fre[d['entity']] = {}
          self.words_fre[d['entity']]['f_source1num'] = d['f_source1num']
          self.words_fre[d['entity']]['f_source2num'] = d['f_source2num']
        })
      }



      return word_array
    },

    getEntityArray: function(type) {
      let self = this
      let entitiesInfo = Global.entitiesInfo

      let source1_array = entitiesInfo[Global.source1name][type],
        source2_array = entitiesInfo[Global.source2name][type]

      // console.log(source1_array, source2_array)

      let sum = {}

      source1_array.forEach(d => {
        if (sum[d[0]] == undefined) {
          sum[d[0]] = { 'entity': d[0], 'f_source1num': 0, 'm_source2num': 0 }
        }
        // 过滤后的数量, mouse over 的数量
        // 
        sum[d[0]]['m_source1num'] = d[1]
        sum[d[0]]['f_source1num'] = d[1]
      })


      source2_array.forEach(d => {
        if (sum[d[0]] == undefined) {
          sum[d[0]] = { 'entity': d[0], 'f_source1num': 0, 'm_source2num': 0 }
        }
        sum[d[0]]['m_source2num'] = d[1]
        sum[d[0]]['f_source2num'] = d[1]
      })

      let entity_array = Object.values(sum)

      entity_array.sort((a, b) => {
        return (b['f_source1num'] + b['f_source2num']) - (a['f_source1num'] + a['f_source2num'])
      })

      // return entity_array.map(d => {
      //   return [d, sum[d][0], sum[d][1]]
      // })
      entity_array = entity_array.slice(0, 300)

      entity_array = entity_array.filter(d => {
        return d['entity'] != 'us'
      })

      entity_array.forEach(d => {
        self.words_fre[d['entity']] = {}
        self.words_fre[d['entity']]['f_source1num'] = d['f_source1num']
        self.words_fre[d['entity']]['f_source2num'] = d['f_source2num']
      })

      // entity_array.forEach(d => {
      //   d['_source1num'] = Global.wordsFre[d['entity']][1]
      //   d['_source2num'] = Global.wordsFre[d['entity']][2]
      // })
      return entity_array
    },

    removeEntity: function(entity) {
      let self = this
      let index = Global.selectedEntities.indexOf(entity)
      Global.selectedEntities.splice(index, 1)

      self.$store.state.changeSelectedEntities = Math.random()
    }


  }
}

</script>
<style>
#listcompare {
  position: absolute;
  left: 0px;
  top: 0px;
  width: 100%;
  height: 100%;
}

</style>
