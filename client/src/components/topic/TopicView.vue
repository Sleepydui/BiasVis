<template>
  <div id='topic_panel'>
    <div class="view_header">
      Topic View
    </div>
    <div id="topic_panel_content">
      <MyTopicPanel v-for="topicInfo in topicsArray" :topicInfo='topicInfo' :key='topicInfo.id'> </MyTopicPanel>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

import MyTopicPanel from './MyTopicPanel.vue'

export default {
  name: 'topicView',
  components: { MyTopicPanel },
  data() {
    return {
      topicsArray: [],
      firstCalculation: false,
      id2name: {}
    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida', 'finishMapLoading', 'filterArticles', 'compareArticle']),
  },

  mounted: function() {
    Global.keywordsShown = true
    if (Global.hTree != undefined) {
      let articles = Object.keys(Global.articleDetails)
      this.process(articles, false)
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      let articles = Object.keys(Global.articleDetails)
      this.firstCalculation = true
      this.process(articles, false)
    },
    filterArticles: function() {
      if (Global.filterSource == 'mouseOverTopic') {
        return
      }
      if (Global.filterSource == 'mouseOutTopic') {
        return
      }
      if (Global.filterSource != 'topic') {
        this.update(Global.filteredArticles)
      }
    },
    compareArticle: function() {
      this.update(Global.comparedArticles)
    },
  },
  methods: {

    process: function(articles, tag) {
      let self = this
      let topics_keywords = Global.topicsInfo['topics_keywords']
      let topics_importance_info = self.calTopicContribution(articles)

      let topics_importance = topics_importance_info['topics_importance']
      Global.max_importance = topics_importance_info['max_importance']

      self.topicsArray = []

      let topicsArray = []

      for (let i = 0; i < topics_keywords.length; i++) {
        if (topics_importance[i] != undefined) {
          topicsArray.push({ 'topic': i, 'id': 'key' + i + Math.floor(Math.random() * 100000000000), 'words': topics_keywords[i], 'color': Global.topicColorScale(i), 'importance': topics_importance[i] })
        }
      }
      topicsArray.sort((a, b) => {
        // console.log(d3.sum(b.importance))
        return d3.sum(b.importance) - d3.sum(a.importance)
      })

      if (this.firstCalculation) {
        topicsArray.forEach((d, i) => {
          d['name'] = 'T' + i
          self.id2name[d.topic] = 'T' + i
        })
        this.firstCalculation = false
      } else {
        topicsArray.forEach((d, i) => {
          d['name'] = self.id2name[d.topic]
        })
      }

      // console.log("?????", topicsArray)

      topicsArray.forEach(d => {
        if (d.importance[0] + d.importance[1] > 0) {
          self.topicsArray.push(d)
        }
      })
    },

    update: function(_articles) {
      if (_articles != null) {
        let articles = _articles.map(d => d[0])
        // console.log('update', 'articles')
        this.process(articles, true)
      } else {
        let articles = Object.keys(Global.articleDetails)
        this.process(articles, false)
      }
    },

    calTopicContribution: function(articles) {
      let id2topics = Global.id2topics
      let topics_importance = {}
      articles.forEach(d => {
        id2topics[d].forEach(t => {
          if (topics_importance[t[0]] == undefined) {
            topics_importance[t[0]] = [0, 0]
          }
          if (Global.articleDetails[d][Global.sourceIndex] == Global.source1name) {
            topics_importance[t[0]][0] += (+t[1])
          } else {
            topics_importance[t[0]][1] += (+t[1])
          }
        })
      })

      let max_importance = 0

      for (let t in topics_importance) {
        topics_importance[t][0] = Math.floor(topics_importance[t][0] * 10) / 10
        topics_importance[t][1] = Math.floor(topics_importance[t][1] * 10) / 10
        max_importance = Math.max(max_importance, topics_importance[t][0])
        max_importance = Math.max(max_importance, topics_importance[t][1])
      }

      console.log('topics importance', topics_importance)

      return { 'max_importance': max_importance, 'topics_importance': topics_importance }

    }
  }
}

</script>
<style>
#topic_panel {
  position: absolute;
  /*background-color: #f0f0f0;*/
  width: 100%;
  height: 100%;


}

#topic_panel_content {
  position: absolute;
  top: 25px;
  width: 100%;
  height: calc(100% - 25px);
  overflow-y: auto;
  overflow-x: hidden;
}

</style>
