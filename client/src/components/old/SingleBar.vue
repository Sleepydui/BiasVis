<template>
  <div id="single">
    <div id="single_header">
      <el-select v-model="value" placeholder="Select" @change="changeDimension()">
        <el-option v-for="item in options" :key="item" :label="item" :value="item">
        </el-option>
      </el-select>
      <el-select v-model="top_shown" placeholder="Select" @change="changeNumber()" class='item_show_num'>
        <el-option v-for="item in number_array" :key="item" :label="item" :value="item">
        </el-option>
      </el-select>
    </div>
    <div id="single_inner"> </div>
  </div>
</template>
<script>
export default {
  name: 'Main',
  data() {
    return {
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
      number_array: [30, 50, 70, 100, 'all'],
      top_shown: 30,
      value: '事件',
      news_array: 0
    }
  },

  mounted: function() {
    this.loadData()
  },
  methods: {
    loadData: function() {

      let self = this
      let filename = "哈萨克斯坦全境进入紧急状态_content_translated.csv"

      self.topKeyValues = {}

      d3.csv('static/' + filename).then(function(alldata) {
        // console.log(alldata)
        self.dimensions = alldata.columns
        self.news_array = alldata.slice(0, alldata.length - 1)

        // 里面有url重复的新闻

        self.news_array = self.removeDuplicates(self.news_array)
        Global.news_array = self.news_array
        self.buildTopKeys()
        console.log(self.topKeyValues)
        Global.topKeyValues = self.topKeyValues
        self.drawDistribution(self.value)
      })
    },

    buildTopKeys: function() {
      let self = this
      for (let i = 0; i < self.dimensions.length; i++) {
        self.topKeyValues[self.dimensions[i]] = self.getTopKeyValues(self.news_array, self.dimensions[i])
      }
    },
    getTopKeyValues: function(array, key) {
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

      return { 'array': array_a, 'dict': dict }
    },

    changeDimension: function() {
      let self = this
      console.log(self.value)
      self.drawDistribution(self.value)

      $('#coverage_inner').empty()
      $('#single_inner3').empty()
    },
    removeDuplicates: function(array) {
      let urlSet = new Set()
      let news_array = []
      for (let i = 0; i < array.length; i++) {
        if (!urlSet.has(array[i]['url'])) {
          news_array.push(array[i])
          urlSet.add(array[i]['url'])
        }
      }
      return news_array
    },

    changeNumber: function() {
      let self = this
      console.log(self.value)
      self.drawDistribution(self.value)

      $('#coverage_inner').empty()
      $('#single_inner3').empty()
    },

    drawDistribution: function(dimension) {

      let self = this

      $('#coverage_inner').empty()
      $('#single_inner3').empty()
      $('#content_inner').empty()

      let top_shown = self.top_shown

      if (top_shown == 'all') {
        top_shown = self.topKeyValues[dimension]['array'].length
      }

      let bar_height = 20
      let bar_space = 5

      let topValues = self.topKeyValues[dimension]['array'].slice(0, top_shown)

      console.log(topValues)

      let width = $('#single_inner').width(),
        height = $('#single_inner').height() - 2,
        padding = { 'left': 10, 'top': 70, 'right': 10, 'bottom': 10 }

      $('#single_inner').empty()

      let svg = d3.select('#single_inner').append('svg')
        .attr('width', width * 1.2)
        .attr('height', top_shown * (bar_height + bar_space) + padding.top + padding.bottom)
        .append('g')
        .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')


      svg.append('text')
        .attr('x', width / 2)
        .attr('y', -1 * padding.top + 2)
        .text('#总新闻数量: ' + self.news_array.length + '   ' + '#' + self.value + ': ' + self.topKeyValues[dimension]['array'].length)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'hanging')
        .style('font-size', '0.8rem')

      let view_width = width - padding.left - padding.right
      let view_height = top_shown * (bar_height + bar_space)

      let bar_max_width = view_width * 0.4

      let bar_x = view_width * 0.6


      let scale = d3.scaleLinear().domain([0, d3.max(topValues, d => d[1])]).range([0, bar_max_width]).nice()


      let bar_g = svg.append('g').selectAll('g')
        .data(topValues)
        .enter()
        .append('g')
        .attr('transform', (d, i) => {
          return 'translate(' + bar_x + ',' + i * (bar_height + bar_space) + ')'
        })
        .attr('class', 'single_bar')
        .attr('cursor', 'pointer')
        .on('click', (d, i, e) => {
          if (Global.selectedValue != d[0]) {
            Global.selectedDimension = dimension
            Global.selectedValue = d[0]
            d3.selectAll('.single_bar').style('opacity', 0.5)
            d3.select(e[i]).style('opacity', 1)
            $('#single_inner3').empty()
            $('#content_inner').empty()
            self.$store.state.selectDimensionValue = Math.random()
          } else {
            Global.selectedDimension = null
            Global.selectedValue = null
            d3.selectAll('.single_bar').style('opacity', 1)

            $('#coverage_inner').empty()
            $('#single_inner3').empty()
            $('#content_inner').empty()
          }


        })


      bar_g.append('rect')
        .attr('x', 0)
        .attr('y', 0)
        .attr('width', d => {
          return scale(d[1])
        })
        .attr('height', bar_height)
        .style('fill', 'steelblue')

      bar_g.append('text')
        .text(d => d[1])
        .attr('x', d => {
          return scale(d[1]) + 5
        })
        .attr('y', bar_height / 2)
        .attr('text-anchor', 'start')
        .attr('alignment-baseline', 'middle')
        .style('font-size', '0.8rem')


      bar_g.append('text')
        .text(d => d[0])
        .attr('x', d => {
          return -2
        })
        .attr('y', bar_height / 2)
        .attr('text-anchor', 'end')
        .attr('alignment-baseline', 'middle')
        .style('font-size', d => {
          if (dimension == '事件' || dimension == '报道标题（中文）') {
            return '0.6rem'
          }
          return '0.8rem'
        })
        .append('title')
        .text(d => d[0])

      let axis = svg
        .append("g")
        .attr('class', 'axis')
        .attr("transform", "translate(" + (bar_x) + ", -5)")
        .call(d3.axisTop(scale).ticks(5))


    }

  }
}

</script>
<style scoped>
#single {
  top: 5px;
  position: absolute;
  width: calc(30% - 5px);
  left: 5px;
  height: calc(100% - 5px);
  border: 1px solid #eee;
  border-radius: 3px;
}

#single_inner {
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
