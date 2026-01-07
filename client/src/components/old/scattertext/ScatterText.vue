<template>
  <div id="scattertext">
    <div id="scattertext_header">
    </div>
    <div id="scattertext_inner"> </div>
  </div>
</template>
<script>
export default {
  name: 'Main',
  data() {
    return {
      value: '事件',
      news_array: 0,
      max_bias: 0.3,
      max_coverage: 1
    }
  },

  mounted: function() {
    this.loadData()
  },
  methods: {
    loadData: function() {

      let self = this
      let filename = "setn_tvbs.json"

      self.topKeyValues = {}

      d3.json('static/' + filename).then(function(alldata) {
        console.log(alldata)
        Global.alldata = alldata
        self.process(alldata)
        self.alldata = alldata
        // self.news1_loc = self.getTopEntity2(alldata['data1'], 'keyword')
        // self.news2_loc = self.getTopEntity2(alldata['data2'], 'keyword')
        self.news1_per = self.getTopEntity2(alldata['data1'], 'PER')
        self.news2_per = self.getTopEntity2(alldata['data2'], 'PER')

        self.news1_word = self.getTopEntity2(alldata['data1'], 'keyword')
        self.news2_word = self.getTopEntity2(alldata['data2'], 'keyword')

        // console.log(news1_loc, news1_per, news2_loc, news2_per)
        self.init()

        self.entity_info = {}
        self.person_array = self.drawScatterText(self.news1_per, self.news2_per, 'PER')

        self.person_array.forEach(d => {
          self.entity_info[d.entity] = d
        })

        self.keyword_array = self.drawScatterText(self.news1_word, self.news2_word, 'WORD')

        self.keyword_array.forEach(d => {
          self.entity_info[d.entity] = d
        })

        self.person_keyword_connections = self.buildConnections(self.person_array, self.keyword_array)

        // console.log(self.person_keyword_connections)

        self.drawConnections(self.person_keyword_connections)
      })
    },

    init: function() {
      let self = this

      console.log('drawScatterText')

      let div_name = '#scattertext_inner'

      $(div_name).empty()

      let width = $(div_name).width(),
        height = $(div_name).height(),
        padding = { 'left': 100, 'top': 50, 'right': 30, 'bottom': 50 }



      self.svg = d3.select(div_name).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')

      self.connection_g = self.svg.append('g')
      self.scatter_g = self.svg.append('g')

      self.view_width = width - padding.left - padding.right
      self.view_height = height - padding.top - padding.bottom


      self.view_width = self.view_height = Math.min(self.view_width, self.view_height)


      // self.max_coverage = Math.ceil(self.max_coverage * 10) / 10

      console.log('max_bias: ' + self.max_bias)
      console.log('max_coverage: ' + self.max_coverage)

      self.radius = 5

      self.xscale = d3.scaleLinear().domain([0, self.max_coverage * 0.5, self.max_coverage]).range([0, self.view_width * 0.8, self.view_height])

      self.yscale = d3.scaleLinear().domain([self.max_coverage, self.max_coverage * 0.5, 0]).range([0, self.view_height * 0.2, self.view_height])

      self.biasColorScale = self.setBiasColorScale(self.max_bias)

      let xaxis = self.svg
        .append("g")
        .attr('class', 'axis')
        .attr("transform", "translate(0," + self.view_height + ")")
        .call(d3.axisBottom(self.xscale).ticks(5))

      xaxis.append('text')
        .text('SETN')
        .attr('x', self.view_width + 10)
        .style('font-size', '1rem')
        .attr('text-anchor', 'start')
        .style('fill', 'black')


      let yaxis = self.svg
        .append("g")
        .attr('class', 'axis')
        .call(d3.axisLeft(self.yscale).ticks(5))


      yaxis.append('text')
        .attr('y', -10)
        .text('TVBS')
        .style('font-size', '1rem')
        .attr('text-anchor', 'start')
        .style('fill', 'black')


    },

    process: function(alldata) {
      let time_parse1 = d3.timeParse("%m/%d/%Y %H:%M")
      let time_parse2 = d3.timeParse("%Y-%m-%d %H:%M:%S")
      let time_format = d3.timeFormat("%Y-%m-%d %H:%M:%S")

      alldata['data1'].forEach(d => {
        d.date = time_parse1(d.date)
        d.datestr = time_format(d.date)
      })
      alldata['data2'].forEach(d => {
        d.date = time_parse2(d.date)
        d.datestr = time_format(d.date)
      })
    },
    getTopEntity: function(data_array, type) {
      let top = 50

      let article_num = {}

      for (let article of data_array) {
        let entity_set = new Set()
        for (let word of article['words']) {
          if (word[1] == type) {
            if (!entity_set.has(word[0])) {
              entity_set.add(word[0])
            }
          }
        }

        for (let entity of entity_set) {
          if (!article_num[entity]) {
            article_num[entity] = 0
          }
          article_num[entity] += 1
        }
      }
      // console.log(article_num)

      let entities = Object.keys(article_num).map(d => {
        return [d, article_num[d], article_num[d] / data_array.length]
      })

      entities.sort((a, b) => {
        return b[1] - a[1]
      })
      return entities.slice(0, top)
    },

    getTopEntity2: function(data_array, type) {

      let top = 50

      let article_num = {}

      let entity_set = new Set(Global.alldata['keywords'])

      if (type == 'LOC') {
        entity_set = new Set(Global.alldata['location'])
      }

      if (type == 'PER') {
        entity_set = new Set(Global.alldata['person'])
      }

      for (let entity of entity_set) {
        article_num[entity] = 0

        for (let article of data_array) {
          if (article['text'].indexOf(entity) >= 0) {
            article_num[entity]++
          }
        }
      }


      // console.log(article_num)

      let entities = Object.keys(article_num).map(d => {
        return [d, article_num[d], article_num[d] / data_array.length]
      })

      entities.sort((a, b) => {
        return b[1] - a[1]
      })

      // console.log(entities, d3.max(entities, d => d[2]))

      // self.max_coverage = Math.max(self.max_coverage, d3.max(entities, d => d[2]))


      return entities.slice(0, top)
    },

    buildConnections: function(array1, array2) {
      let edges = []
      for (let i = 0; i < array1.length; i++) {
        for (let j = 0; j < array2.length; j++) {
          let a = {}
          a['source'] = array1[i]['entity']
          a['target'] = array2[j]['entity']
          a['news1_weight'] = 0
          a['news2_weight'] = 0

          // console.log(a)

          for (let k = 0; k < Global.alldata['data1'].length; k++) {
            if (Global.alldata['data1'][k]['text'].indexOf(a['source']) >= 0 && Global.alldata['data1'][k]['text'].indexOf(a['target'])) {
              a['news1_weight']++
            }

          }


          for (let k = 0; k < Global.alldata['data2'].length; k++) {
            if (Global.alldata['data2'][k]['text'].indexOf(a['source']) >= 0 && Global.alldata['data2'][k]['text'].indexOf(a['target'])) {
              a['news2_weight']++
            }

          }

          edges.push(a)
        }
      }

      edges.forEach(d => {
        d.news1_weight_percent = d.news1_weight / Global.alldata['data1'].length
        d.news2_weight_percent = d.news2_weight / Global.alldata['data2'].length
      })

      return edges.filter(d => {
        return d.news1_weight + d.news2_weight > 0
        // return d.news1_weight > 50
        // return d.news2_weight > 20
      })

    },

    drawScatterText: function(array1, array2, type) {

      let self = this

      let array = self.mergeEntities(array1, array2)

      let array_g = self.connection_g.append('g')
        .selectAll('g')
        .data(array)
        .enter()
        .append('g')
        .attr('transform', d => {
          d.x = self.xscale(d.news1_percent)
          d.y = self.yscale(d.news2_percent)
          return 'translate(' + self.xscale(d.news1_percent) + ',' + (self.yscale(d.news2_percent)) + ')'
        })
        .on('click', (d, i, e) => {

          d3.selectAll('.entity').style('stroke', 'white')
          if (Global.selectedEntity != d.entity) {
            Global.selectedEntity = d.entity
            d3.select(e[i]).select('circle').style('stroke', 'gray')
          } else {
            Global.selectedEntity = null
          }
          self.$store.state.selectEntity = Math.random()
        })



      array_g.append('circle')
        .attr('r', self.radius)
        .style('fill', d => {
          return self.biasColorScale(d.news1_percent - d.news2_percent)
        })
        .attr('class', 'entity')
        .append('title')
        .text(d => {
          return d.news1_percent + ', ' + d.news2_percent
        })


      array_g.append('text')
        .text(d => d.entity)
        .style('font-size', '0.8rem')


      return array

    },

    drawConnections: function(connections) {
      let self = this

      let thre = 0.1

      let lineWidthScale = d3.scaleLinear().domain([0, 1]).range([1, 10])

      self.connection_g.append('g').selectAll('line')
        .data(connections)
        .enter()
        .append('line')
        .attr('x1', d => {
          return self.entity_info[d.source].x
        })
        .attr('y1', d => {
          return self.entity_info[d.source].y
        })
        .attr('x2', d => {
          return self.entity_info[d.target].x
        })
        .attr('y2', d => {
          return self.entity_info[d.target].y
        })
        .style('stroke', 'red')
        .style('stroke-opacity', 0.3)
        .style('stroke-width', d => {
          if (d.news1_weight_percent > thre) {
            return lineWidthScale(d.news1_weight_percent)
          } else {
            return 0
          }
          // return d.news1_weight / 10
        })


      self.connection_g.append('g').selectAll('line')
        .data(connections)
        .enter()
        .append('line')
        .attr('x1', d => {
          return self.entity_info[d.source].x
        })
        .attr('y1', d => {
          return self.entity_info[d.source].y
        })
        .attr('x2', d => {
          return self.entity_info[d.target].x
        })
        .attr('y2', d => {
          return self.entity_info[d.target].y
        })
        .style('stroke', 'blue')
        .style('stroke-opacity', 0.3)
        .style('stroke-width', d => {
          if (d.news2_weight_percent > thre) {
            return lineWidthScale(d.news2_weight_percent)
          } else {
            return 0
          }
        })

    },

    mergeEntities: function(array1, array2) {
      let entities = []

      let entity_dict = {}

      for (let i = 0; i < array1.length; i++) {
        if (!entity_dict[array1[i][0]]) {
          entity_dict[array1[i][0]] = {
            'news1_num': array1[i][1],
            'news1_percent': array1[i][2],
            'news2_num': 0,
            'news2_percent': 0
          }
        } else {
          entity_dict[array1[i][0]]['news1_num'] = array1[i][1]
          entity_dict[array1[i][0]]['news1_percent'] = array1[i][2]
        }

        if (!entity_dict[array2[i][0]]) {
          entity_dict[array2[i][0]] = {
            'news2_num': array2[i][1],
            'news2_percent': array2[i][2],
            'news1_num': 0,
            'news1_percent': 0
          }
        } else {
          entity_dict[array2[i][0]]['news2_num'] = array2[i][1]
          entity_dict[array2[i][0]]['news2_percent'] = array2[i][2]
        }
      }

      for (let entity in entity_dict) {
        let a = entity_dict[entity]
        a['entity'] = entity
        entities.push(a)
      }

      return entities
    },

    setBiasColorScale: function(max_bias) {
      // dif [-1, 1]

      let scale = d3.scaleLinear().domain([-1 * max_bias, max_bias]).range([0, 1])


      let a = function(bias) {
        return d3.interpolateRdYlBu(scale(bias))
      }

      return a

    }
  }
}

</script>
<style scoped>
#scattertext {
  top: 5px;
  position: absolute;
  width: calc(60% - 5px);
  left: 5px;
  height: calc(100% - 5px);
  border: 1px solid #eee;
  border-radius: 3px;
}

#scattertext_inner {
  position: absolute;
  top: 50px;
  width: 100%;
  /*height: 100%;*/
  bottom: 10px;
  border: 1px solid #eee;
  border-radius: 3px;
  /*  overflow-y: auto;
  overflow-x: auto;*/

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
