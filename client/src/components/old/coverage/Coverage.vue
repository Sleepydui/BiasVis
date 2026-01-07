<template>
  <div id="coverage">
    <div>
      <el-select v-model="dimensionValue" placeholder="Select" @change="changeDimension()">
        <el-option v-for="item in options" :key="item" :label="item" :value="item">
        </el-option>
      </el-select>
      <el-select v-model="top_shown" placeholder="Select" @change="changeNumber()" class='item_show_num'>
        <el-option v-for="item in number_array" :key="item" :label="item" :value="item">
        </el-option>
      </el-select>
    </div>
    <div id="coverage_inner"> </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';
export default {
  name: 'Main',
  data() {
    return {
      dimensionValue: '报道国家',
      options: [
        '事件',
        '事件发生地',
        '报道国家',
        '大洲',
        '媒体名称',
        '媒体类型',
        '总台语种',
        '报道标题（中文）',
        '日期',
        '是否涉华',
        '是否需现场到达'
      ],
      top_shown: 30,
      sort_by: 'news number',
      number_array: [30, 50, 70, 100, 'all'],
    }
  },

  computed: {
    ...mapGetters(['selectDimensionValue']),
  },

  mounted: function() {
    let self = this
    if (Global.news_array) {
      self.drawCoverage([Global.selectedDimension, Global.selectedValue], self.dimensionValue)
    }
  },
  watch: {
    selectDimensionValue: function() {
      let self = this
      self.drawCoverage([Global.selectedDimension, Global.selectedValue], self.dimensionValue)
    }
  },
  methods: {
    loadData: function() {

      let self = this



      self.ch2en = {
        '事件': 'event',
        '事件发生地': 'event_location',
        '报道国家': 'country',
        '大洲': 'continent',
        '媒体名称': 'media',
        '媒体类型': 'media_type',
        '总台语种': 'language',
        '报道标题（中文）': 'title',
        '日期': 'date',
        '是否涉华': 'is_related_to_China',
        '是否需现场到达': 'is_arrival',
        // '爬取的新闻内容': 'content'
      }

      // d3.csv('static/' + filename).then(function(alldata) {
      //   console.log(alldata)
      //   self.dimensions = alldata.columns
      //   self.news_array = alldata.slice(0, alldata.length - 1)

      //   self.buildTopKeys()
      //   // console.log(self.topKeyValues)

      //   // self.drawCoverage(['事件', '缅甸国务资政昂山素季和总统温敏均被判处4年监禁'], '国家')
      // })
    },

    changeDimension: function() {
      let self = this
      console.log(self.dimensionValue)
      self.drawCoverage([Global.selectedDimension, Global.selectedValue], self.dimensionValue)
    },

    changeNumber: function() {
      let self = this
      self.drawCoverage([Global.selectedDimension, Global.selectedValue], self.dimensionValue)
    },

    getTopKeyValues: function(array, key) {

      let self = this
      let dict = {}
      for (let i = 0; i < array.length; i++) {
        if (dict[array[i][key]] == undefined) {
          dict[array[i][key]] = 0
        }
        dict[array[i][key]]++
      }

      let keys = Object.keys(dict)

      keys.sort((a, b) => {
        return dict[b] - dict[a]
      })



      let array_a = keys.map(d => {
        return [d, dict[d]]
      })

      if (this.sort_by == 'percent') {
        array_a.sort((a, b) => {
          return b[1] / Global.topKeyValues[self.dimensionValue]['dict'][b[0]] - a[1] / Global.topKeyValues[self.dimensionValue]['dict'][a[0]]
        })
      }
      return { 'array': array_a, 'dict': dict }
    },

    drawCoverage: function(target, coverage_dimension) {

      let self = this
      let sub_news_array = Global.news_array.filter(d => {
        return d[target[0]] == target[1]
      })

      let topValues = self.getTopKeyValues(sub_news_array, coverage_dimension)['array']


      console.log(topValues)

      let top_shown = self.top_shown

      if (top_shown == 'all') {
        top_shown = topValues.length
      }


      let bar_height = 20
      let bar_space = 5
      let width = $('#coverage_inner').width(),
        height = $('#coverage_inner').height() - 2,
        padding = { 'left': 30, 'top': 70, 'right': 40, 'bottom': 30 }

      $('#coverage_inner').empty()

      let svg = d3.select('#coverage_inner').append('svg')
        .attr('width', width * 2)
        .attr('height', top_shown * (bar_height + bar_space) + padding.top + padding.bottom)
        .append('g')
        .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')


      width = width * 1.5
      let view_width = width - padding.left - padding.right
      let view_height = top_shown * (bar_height + bar_space)

      svg.append('text')
        .attr('x', view_width / 2)
        .attr('y', -1 * padding.top + 2)
        .text(Global.selectedDimension + ':' + '"' + Global.selectedValue + '" is related to ' + ': ' + topValues.length + ' ' + self.dimensionValue)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'hanging')
        .style('font-size', '0.8rem')

      let middle_text_width = view_width * 0.2



      if (coverage_dimension == '报道标题（中文）' || coverage_dimension == '事件') {
        middle_text_width = view_width * 0.4
      }






      let bar_max_width = (view_width - middle_text_width) / 3

      svg.append('text')
        .text('右侧轴：新闻数量')
        .attr('x', view_width / 2 + middle_text_width / 2)
        .attr('y', -1 * padding.top / 2)
        .attr('text-anchor', 'start')
        .attr('alignment-baseline', 'bottom')
        .style('cursor', 'pointer')
        .style('font-size', '0.8rem')
        .on('click', d => {
          self.sort_by = 'news number'
          self.drawCoverage([Global.selectedDimension, Global.selectedValue], self.dimensionValue)
        })



      svg.append('text')
        .text('（左侧轴：右侧新闻数量）/ （' + self.dimensionValue + '为该值的所有新闻数量 ）(%)')
        .attr('x', 5)
        .attr('y', -1 * padding.top / 2)
        .attr('text-anchor', 'start')
        .attr('alignment-baseline', 'bottom')
        .style('font-size', '0.8rem')
        .style('cursor', 'pointer')
        .on('click', d => {
          self.sort_by = 'percent'
          self.drawCoverage([Global.selectedDimension, Global.selectedValue], self.dimensionValue)
        })



      let scale = d3.scaleLinear().domain([0, d3.max(topValues, d => d[1])]).range([0, bar_max_width]).nice()


      topValues = topValues.slice(0, top_shown)


      let bar_g = svg.append('g').selectAll('g')
        .data(topValues)
        .enter()
        .append('g')
        .attr('class', 'coverage_bar')
        .attr('transform', (d, i) => {
          return 'translate(0,' + i * (bar_height + bar_space) + ')'
        })
        .on('click', (d, i, e) => {
          if (Global.selectedValue2 != d[0]) {
            Global.selectedDimension2 = coverage_dimension
            Global.selectedValue2 = d[0]
            d3.selectAll('.coverage_bar').style('opacity', 0.5)
            d3.select(e[i]).style('opacity', 1)
            self.$store.state.selectDimensionValue2 = Math.random()
          } else {
            Global.selectedDimension2 = null
            Global.selectedValue2 = null
            d3.selectAll('.coverage_bar').style('opacity', 1)
            $('#single_inner3').empty()
            // $('#content').empty()
          }
        })


      let middle_text_g = bar_g.append('g').attr('transform', 'translate(' + (view_width / 2) + ', 0)')

      middle_text_g.append('text')
        .attr('x', 0)
        .attr('y', bar_height / 2)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'middle')
        .text(d => d[0])
        .style('font-size', d => {
          if (coverage_dimension == '报道标题（中文）' || coverage_dimension == '事件') {
            return '0.6rem'
          }
          return '0.8rem'
        })
        .attr('cursor', 'pointer')
        .append('title')
        .text(d => d[0])

      let right_num_g = bar_g.append('g').attr('transform', 'translate(' + (view_width / 2 + middle_text_width / 2) + ', 0)')
        .attr('class', 'bar')

      right_num_g.append('rect')
        .attr('x', 0)
        .attr('y', 0)
        .attr('width', d => {
          return scale(d[1])
        })
        .attr('height', bar_height)
        .style('fill', 'steelblue')

      right_num_g.append('text')
        .text(d => d[1])
        .attr('x', d => {
          return scale(d[1]) + 2
        })
        .attr('y', bar_height / 2)
        .attr('text-anchor', 'start')
        .attr('alignment-baseline', 'middle')
        .style('font-size', '0.8rem')



      topValues.forEach(d => {
        d.push(d[1] / Global.topKeyValues[coverage_dimension]['dict'][d[0]])
      })


      let percent_scale = d3.scaleLinear().domain([0, d3.max(topValues, d => d[2])]).range([0, bar_max_width]).nice()




      let left_percent_g = bar_g.append('g').attr('transform', 'translate(' + (view_width / 2 - middle_text_width / 2 - bar_max_width) + ', 0)')

      // console.log(self.topValues)

      left_percent_g.append('rect')
        .attr('x', d => {
          return bar_max_width - percent_scale(d[2])
        })
        .attr('y', 0)
        .attr('width', d => {
          return percent_scale(d[2])
        })
        .attr('height', bar_height)
        .style('fill', 'steelblue')

      left_percent_g.append('text')
        .attr('x', d => {
          return bar_max_width - percent_scale(d[2]) - 2
        })
        .text(d => Math.floor(d[2] * 1000) / 10)
        .attr('y', bar_height / 2)
        .attr('text-anchor', 'end')
        .attr('alignment-baseline', 'middle')
        .style('font-size', '0.8rem')




      let right_axis = svg
        .append("g")
        .attr('class', 'axis')
        .attr("transform", "translate(" + (view_width / 2 + middle_text_width / 2) + ", -5)")
        .call(d3.axisTop(scale).ticks(4))





      let percent_scale2 = d3.scaleLinear().domain([d3.max(topValues, d => d[2]), 0]).range([0, bar_max_width]).nice()

      let left_axis = svg
        .append("g")
        .attr('class', 'axis')
        .attr("transform", "translate(" + (view_width / 2 - middle_text_width / 2 - bar_max_width) + ", -5)")
        .call(d3.axisTop(percent_scale2).ticks(4))


      left_axis.selectAll("text")
        .text(d => {
          return Math.floor(d * 100)
        })

    }
  }
}

</script>
<style scoped>
#coverage {
  top: 5px;
  position: absolute;
  width: calc(40% - 10px);
  left: calc(30% + 5px);
  height: calc(100% - 5px);
  border: 1px solid #eee;
  border-radius: 3px;
}

#coverage_inner {
  position: absolute;
  top: 50px;
  width: 100%;
  /*height: 100%;*/
  bottom: 10px;
  border: 1px solid #eee;
  border-radius: 3px;
  overflow-y: auto;
  overflow-x: auto;
}

.axis line {
  stroke: #0c233e;
}

.axis path {
  stroke: #0c233e;
}

.axis text {
  font-size: 0.5rem;
  color: #0c233e;
  /*font-family: 'Avenir', Helvetica, Arial, sans-serif;*/
  /*font-family: Roboto;*/

}

.bar text {
  font-size: 0.7rem;
  color: #0c233e;
  /*font-family: 'Avenir', Helvetica, Arial, sans-serif;*/
  /*font-family: Roboto;*/
}

</style>
