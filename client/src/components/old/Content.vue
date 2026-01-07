<template>
  <div id="content">
    <div>
      <button id='showOriginalNews'> {{ label }}
      </button>
    </div>
    <div id="content_inner">
      <div v-for="news in news_list" :key="news['数据ID']" class='news'>
        <div v-if="showOriginal" style='font-size: 0.8rem'>
          报道标题: <span style='font-weight: bold'> {{ news['爬取的新闻标题']}} </span>
        </div>
        <div v-else style='font-size: 0.8rem'>
          报道标题（中文）: <span style='font-weight: bold'> {{ news['报道标题（中文）']}} </span>
        </div>
        <div style='font-size: 0.8rem'>
          日期: <span style='font-weight: bold'> {{ news['日期']}} </span>
        </div>
        <div style='font-size: 0.8rem'>
          报道媒体: <span style='font-weight: bold'> {{ news['媒体名称']}} </span>
        </div>
        <div v-if="showOriginal" style='font-size: 0.8rem'>
          报道内容: {{ news['爬取的新闻内容']}}
        </div>
        <div v-else style='font-size: 0.8rem'>
          报道内容（中文）: {{ news['翻译后的新闻内容']}}
        </div>
        <div style='font-size: 0.8rem'>
          url: {{ news['url']}}
        </div>
      </div>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';
export default {
  name: 'Content',
  data() {
    return {
      news_list: [],
      showOriginal: false,
      label: "显示原始新闻内容"
    }
  },

  computed: {
    ...mapGetters(['selectNews', 'selectDimensionValue2']),
  },

  mounted: function() {
    // this.loadData()
    let self = this
    $('#showOriginalNews').on('click', () => {
      self.showOriginal = !self.showOriginal
      console.log(self.showOriginal)
      if (self.showOriginal) {
        self.label = "显示翻译后的新闻内容"
      } else {
        self.label = "显示原始新闻内容"
      }
    })
  },

  watch: {
    selectNews: function() {
      Global.selectedNews.sort((a, b) => {
        return a['日期'] - b['日期']
      })

      this.news_list = Global.selectedNews
    },

    selectDimensionValue2: function() {
      this.news_list = []
    }
  },
  methods: {

  }
}

</script>
<style scoped>
#content {
  position: absolute;
  width: calc(30% - 5px);
  left: calc(70% + 5px);
  top: 50%;
  bottom: 5px;
  border: 1px solid #eee;
  border-radius: 3px;
  overflow: auto;
}

.news {
  border-bottom: 1px solid #888;
  text-align: left;
  padding-left: 5px;
  padding-top: 5px;
  padding-right: 5px;
  padding-bottom: 5px;

}

</style>
