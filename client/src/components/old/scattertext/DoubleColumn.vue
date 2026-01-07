<template>
  <div id="content">
    <div style="border-bottom: 2px solid #888; height: 30px">
      <div style="position: absolute; width: 50%; left: 0">
        SETN
      </div>
      <div style="position: absolute; width: 50%; left: 50%">
        TVBS
      </div>
    </div>
    <div id="content_inner" style="position: absolute; top: 30px; height: 100%; overflow-y: auto;">
      <div v-for="(news_pair, index) in news_pair_list" :key="'pair' + index" class='news'>
        <el-row>
          <el-col :span="12">
            <div v-if="news_pair[0] != null ">
              <div style='font-size: 0.8rem'>
                Title: <span style='font-weight: bold'> {{ news_pair[0]['title']}} </span>
              </div>
              <div style='font-size: 0.8rem'>
                Date: <span style='font-weight: bold'> {{ news_pair[0]['datestr']}} </span>
              </div>
              <div style='font-size: 0.8rem;'>
                Content: <span style='font-weight: bold; white-space:pre-wrap'> {{ news_pair[0]['text'] }} </span>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div v-if="news_pair[1] != null ">
              <div style='font-size: 0.8rem'>
                Title: <span style='font-weight: bold'> {{ news_pair[1]['title']}} </span>
              </div>
              <div style='font-size: 0.8rem'>
                Date: <span style='font-weight: bold'> {{ news_pair[1]['datestr']}} </span>
              </div>
              <div style='font-size: 0.8rem;'>
                Content: <span style='font-weight: bold; white-space:pre-wrap'> {{ news_pair[1]['text'].strip() }} </span>
              </div>
            </div>
          </el-col>
        </el-row>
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
      news_pair_list: []
    }
  },

  computed: {
    ...mapGetters(['selectEntity']),
  },

  mounted: function() {
    // this.loadData()
    let self = this

  },

  watch: {
    selectEntity: function() {
      let self = this
      self.getNewsPairs()
    }
  },
  methods: {
    getNewsPairs: function() {
      let self = this
      if (Global.selectedEntity == null) {
        self.news_pair_list = []
      } else {




        let news_list1 = Global.alldata['data1'].filter(d => {
          if (d.text.indexOf(Global.selectedEntity) >= 0) {
            return true
          } else {
            return false
          }
        })

        news_list1.sort((a, b) => {
          return a.date - b.date
        })

        let news_list2 = Global.alldata['data2'].filter(d => {
          if (d.text.indexOf(Global.selectedEntity) >= 0) {
            return true
          } else {
            return false
          }
        })

        news_list2.sort((a, b) => {
          return a.date - b.date
        })

        self.news_pair_list = self.makePairs(news_list1, news_list2)

      }
    },

    makePairs(array1, array2) {
      let array = []

      let ci = Math.min(array1.length, array2.length)

      for (let i = 0; i < ci; i++) {
        array.push([array1[i], array2[i]])
      }

      for (let i = ci; i < array1.length; i++) {
        array.push([array1[i], null])
      }

      for (let i = ci; i < array2.length; i++) {
        array.push([null, array2[i]])
      }

      return array
    }
  }
}

</script>
<style scoped>
#content {
  top: 5px;
  position: absolute;
  width: calc(40% - 5px);
  left: 60%;
  height: calc(100% - 5px);
  border: 1px solid #eee;
  border-radius: 3px;
}

.news {
  border-bottom: 1px solid #888;
  text-align: left;
  padding-left: 5px;
  padding-top: 5px;
  padding-right: 5px;
  padding-bottom: 5px;
  color: #888;

}

</style>
