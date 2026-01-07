<template>
  <div id='timeline'>
    <div class="view_header">
      Timeline View
    </div>
    <div style="position: absolute; left: 55%">
      <!--  <span style="">
        <i class="el-icon-video-play"></i>
      </span> -->
      <i data-v-690c16b8="" v-if="show_brush" class="icon iconfont icon-brush" style="color: #888; font-size: 0.8rem"
        @click="switchInteraction('brush')"></i>
      <i data-v-690c16b8="" v-if="show_click" class="icon iconfont icon-click" style="color: #888; font-size: 0.85rem"
        @click="switchInteraction('click')"></i>
    </div>
    <div id='timeline_content'>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

export default {
  name: 'timeline_content',
  data() {
    return {
      'id': '#timeline_content',
      'all_articles': null,
      'show_brush': true,
      'show_click': false
    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida', 'selectEntity', 'filterArticles', 'refreshView']),
  },

  mounted: function () {
    if (Global.hTree != undefined && Global.articleDetails && Object.keys(Global.articleDetails).length > 0) {
      if (this.all_articles == null) {
        this.all_articles = this.process()
      }
      if (this.all_articles && this.all_articles.length > 0) {
        this.time_range = d3.extent(this.all_articles, d => {
          return d.date
        })
        this.drawMediaLineChart(this.all_articles, 'all')
      }
    }
  },

  watch: {
    getTwoNewsMeida: function () {
      // return 
      this.all_articles = this.process()
      this.time_range = d3.extent(this.all_articles, d => {
        return d.date
      })
      // Global.time_range = this.time_range
      this.drawMediaLineChart(this.all_articles, 'all')

    },

    filterArticles: function () {

      if (Global.filterSource == 'timeline') {
        return
      }
      if (Global.filteredArticles != null) {
        let new_articles = Global.filteredArticles.map(d => {
          return { 'id': d[0], 'source': d[Global.sourceIndex], 'headline': d[Global.titleIndex], 'content': d[Global.contentIndex], 'date': d[Global.dateIndex] }
        })

        if (Global.mouseAreaStatus == 'over') {
          this.updateLineChart(new_articles)
        } else {
          this.drawMediaLineChart(new_articles, 'filter')
        }
      } else {
        this.drawMediaLineChart(this.all_articles, 'all')
        // this.updateLineChart(this.process())
      }

    },

    refreshView: function () {
      this.drawMediaLineChart(this.all_articles, 'all')
      Global.brushedTimeRange = null

      // }
    }
    // selectEntity: function() {
    //   if (Global.selectedEntity == null) {
    //     this.updateLineChart(this.all_articles)
    //   } else {
    //     if (Global.selectedEntityType != 'Keyword') {
    //       var new_articles = this.all_articles.filter(d => {
    //         return d['entities'].indexOf(Global.selectedEntity) >= 0
    //       })
    //     } else {
    //       var new_articles = this.all_articles.filter(d => {
    //         return d['words'].indexOf(Global.selectedEntity) >= 0
    //       })
    //     }

    //     this.updateLineChart(new_articles)

    //   }
    // }
  },
  methods: {
    process: function () {
      if (!Global.articleDetails || Object.keys(Global.articleDetails).length === 0) {
        console.warn('Timeline: No article details available')
        return []
      }

      let articles = Object.values(Global.articleDetails)
      // id,source, headline, content, entity, words, date
      let new_articles = articles.map(d => {
        if (!d || !Array.isArray(d) || d.length === 0) {
          return null
        }
        return { 'id': d[0], 'source': d[Global.sourceIndex], 'headline': d[Global.titleIndex], 'content': d[Global.contentIndex], 'date': d[Global.dateIndex] }
      }).filter(d => d !== null && d.date != null)
      
      return new_articles
    },


    updateLineChart: function (articles) {
      console.log('update chart')
      let self = this
      let timestamps = self.timestamps,
        media_width = self.media_width,
        media_num_scale = self.media_num_scale,
        time_scale = self.time_scale

      let histogram_1 = self.getMediaHistogram(timestamps, 'source1', articles),
        histogram_2 = self.getMediaHistogram(timestamps, 'source2', articles)

      // console.log('histogram_1', histogram_1)
      // console.log('histogram_2', histogram_2)

      let max_media_article = Math.max(d3.max(histogram_1, d => d.num), d3.max(histogram_2, d => d.num))

      let num_ticks = [Math.floor(max_media_article / 2), max_media_article]

      let barUpdate1 = self.path1_g.select('g.frontground')
        .selectAll('rect')
        .data(histogram_1)

      // update 就不用加enter
      barUpdate1.transition().duration(100)
        .attr('x', d => {
          return media_width - media_num_scale(d.num)
        })
        .attr('y', d => {
          d.y = time_scale(timestamps[d.index])
          return d.y
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return self.bar_width
        })
        // .style('fill', 'url(#stripe1)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        // .style('stroke', Global.source1Color)
        .style('fill', Global.source1Color)


      barUpdate1.enter()
        .append('rect')
        .transition().duration(100)
        .attr('x', d => {
          return media_width - media_num_scale(d.num)
        })
        .attr('y', d => {
          d.y = time_scale(timestamps[d.index])
          return d.y
        })
        .attr('class', d => {
          return 'bar bar_' + d.index
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return self.bar_width
        })
        .style('fill', Global.source1Color)
        // .style('fill', 'url(#stripe1)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        .attr('class', 'frontground')
        .on('click', d => {
          self.clickBar(d.index)
        })


      barUpdate1.exit().remove()



      let barUpdate2 = self.path2_g.select('g.frontground')
        .selectAll('rect')
        .data(histogram_2)


      barUpdate2.transition()
        .duration(100)
        .attr('x', d => {
          return 0
        })
        .attr('y', d => {
          d.y = time_scale(timestamps[d.index])
          return d.y
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return self.bar_width
        })
        .style('fill', Global.source1Color)
        // .style('fill', 'url(#stripe2)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
      // .style('fill', Global.source2Color)


      barUpdate2.enter()
        .append('rect')
        .transition()
        .duration(100)
        .attr('x', d => {
          return 0
        })
        .attr('class', d => {
          return 'bar bar_' + d.index
        })
        .attr('y', d => {
          d.y = time_scale(timestamps[d.index])
          return d.y
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return self.bar_width
        })
        // .style('fill', 'url(#stripe2)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        .style('fill', Global.source1Color)
        .on('click', d => {
          self.clickBar(d.index)
        })


      barUpdate2.exit().remove()


      if (!Global.selectedMedia['1'] || !Global.selectedMedia['2']) {
        // self.similarity_bar_g
        //   .selectAll('rect')
        //   .style('fill', d => {
        //     return 'white'
        //   })
      } else {

        // let histogram_3 = self.getSimilarityHistogram(timestamps, articles)
        // self.similarity_bar_g
        //   .selectAll('rect')
        //   .data(histogram_3)
        //   .attr('y', d => {
        //     d.y = time_scale(timestamps[d.index])
        //     return d.y
        //   })
        //   .style('fill', d => {
        //     return Global.jaccardSimilarityColorScale(d.similarity)
        //   })

      }

    },

    updateNumTicks: function () {
      let self = this
      let num_ticks = [Math.floor(max_media_article / 2), max_media_article]
    },

    drawMediaLineChart: function (articles, tag) {
      let self = this

      if (articles == null || articles.length == 0) {
        console.warn('Timeline: No articles to draw')
        return
      }

      // 检查容器是否存在且有尺寸
      if (!$(self.id).length || $(self.id).width() === 0 || $(self.id).height() === 0) {
        console.warn('Timeline: Container not ready or has zero size')
        return
      }

      // 
      let time_range = this.time_range
      // let time_range = d3.extent(articles, d => {
      //   return d.date
      // })



      articles.sort((a, b) => {
        return a.date - b.date
      })

      let time_granularity = 'day'

      let time_info = this.getTimeStamps(time_range, time_granularity)
      // console.log(time_info)

      let begin = time_info[0],
        end = time_info[1],
        timestamps = time_info[2]

      // 

      self.timestamps = timestamps

      $(self.id).empty()



      let height = $(self.id).height(),
        width = $(self.id).width(),
        padding = { 'left': 10, 'top': 20, 'right': 60, 'bottom': 30 }

      // padding = { 'left': 20, 'top': 40, 'right': 60, 'bottom': 40 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom),
        bar_width = view_height / timestamps.length

      self.bar_width = bar_width





      let time_scale = d3.scaleTime().domain([begin, end]).range([self.bar_width / 2, view_height - self.bar_width / 2])

      let svg = d3.select(self.id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')

      {
        let source_name_g = svg.append('g').attr('class', 'axis')

        source_name_g.append('text')
          .text(Global.source1)
          .attr('y', view_height + 10)
          .attr('x', padding.left + view_width / 4)
          .attr('text-anchor', 'end')
          .attr('alignment-baseline', 'hanging')

        source_name_g.append('text')
          .text(Global.source2)
          .attr('y', view_height + 10)
          .attr('x', padding.left + view_width * 3 / 4)
          .attr('text-anchor', 'start')
          .attr('alignment-baseline', 'hanging')
      }

      let time_ticks = d3.timeDay.every(10).range(begin, end)

      // console.log(ticks)
      // x_ticks = x_ticks.slice(0, x_ticks.length - 1)

      time_ticks.push(end)

      const timeAxis = d3.axisRight(time_scale).tickValues(time_ticks).tickFormat(d3.timeFormat('%m/%d')).tickSize(4)

      let time_axis_g = svg.append("g")
        .attr('class', 'axis')
        .attr("transform", "translate(" + view_width + "," + self.bar_width / 2 + ")")
        .call(timeAxis)


      time_axis_g.select('text')
        .text(d => {
          return d3.timeFormat('%y/%m/%d')(d)
        })

      let similarity_bar_width = 0


      let media_width = (view_width - similarity_bar_width - 8) / 2

      let histogram_1 = self.getMediaHistogram(timestamps, 'source1', articles),
        histogram_2 = self.getMediaHistogram(timestamps, 'source2', articles)

      // console.log(histogram_1, histogram_2)

      let max_media_article = Math.max(d3.max(histogram_1, d => d.num), d3.max(histogram_2, d => d.num))

      let num_ticks = [Math.floor(max_media_article / 2), max_media_article]

      let num_tick_length = 5

      let tick_axis_top = -2

      let media_num_scale = d3.scaleLinear().domain([0, max_media_article]).range([0, media_width])


      let path1_g = svg.append('g').attr('transform', 'translate(' + (view_width / 2 - media_width - similarity_bar_width / 2 - 1) + ', 0)')

      this.media_num_scale = media_num_scale
      this.media_width = media_width
      this.time_scale = time_scale



      path1_g
        .append('g')
        .attr('class', 'background')
        .selectAll('rect')
        .data(histogram_1)
        .enter()
        .append('rect')
        // .attr('class', d => {
        //   return 'bar_' + d.index
        // })
        .attr('x', d => {
          return media_width - media_num_scale(d.num)
        })
        .attr('y', d => {
          return time_scale(timestamps[d.index])
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return bar_width
        })
        // .style('fill', 'url(#stripe1)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        .style('fill', Global.source1Color)
        .style('opacity', 0.2)
        .on('click', d => {
          self.clickBar(d.index)
        })


      path1_g.append('g')
        .attr('class', 'frontground')
        .selectAll('rect')
        .data(histogram_1)
        .enter()
        .append('rect')
        .attr('class', d => {
          return 'bar bar_' + d.index
        })
        .attr('x', d => {
          return media_width - media_num_scale(d.num)
        })
        .attr('y', d => {
          d.y = time_scale(timestamps[d.index])
          return d.y
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return bar_width
        })
        .style('fill', Global.source1Color)
        // .style('fill', 'url(#stripe1)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        .on('click', d => {
          self.clickBar(d.index)
        })







      this.path1_g = path1_g

      let source1_tick_g = path1_g.append('g')
        .selectAll('g')
        .data(num_ticks)
        .enter()
        .append('g')
        .attr('transform', d => {
          return 'translate(' + (media_width - media_num_scale(d)) + ',' + tick_axis_top + ')'
        })
        .attr('class', 'axis')

      source1_tick_g.append('line')
        .attr('y1', 0)
        .attr('y2', -1 * num_tick_length)
        .style('stroke-width', 1)
        .style('stroke', '#ccc')

      source1_tick_g.append('text')
        .text(d => d)
        .attr('x', 0)
        .attr('y', -1 * num_tick_length)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'bottom')



      let path2_g = svg.append('g')
        .attr('transform', 'translate(' + (view_width / 2 + similarity_bar_width / 2 + 1) + ', 0)')


      this.path2_g = path2_g


      path2_g
        .append('g')
        .attr('class', 'background')
        .selectAll('rect')
        .data(histogram_2)
        .enter()
        .append('rect')
        // .attr('class', d => {
        //   return 'bar_' + d.index
        // })
        .attr('x', d => {
          return 0
        })
        .attr('y', d => {
          return time_scale(timestamps[d.index])
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return bar_width
        })
        // .style('fill', 'url(#stripe2)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        .style('fill', Global.source1Color)
        .style('opacity', 0.2)
        .on('click', d => {
          self.clickBar(d.index)
        })


      path2_g
        .append('g')
        .attr('class', 'frontground')
        .selectAll('rect')
        .data(histogram_2)
        .enter()
        .append('rect')
        .attr('class', d => {
          return 'bar bar_' + d.index
        })
        .attr('x', d => {
          return 0
        })
        .attr('y', d => {
          d.y = time_scale(timestamps[d.index])
          return d.y
        })
        .attr('width', d => {
          return media_num_scale(d.num)
        })
        .attr('height', d => {
          return bar_width
        })
        // .style('fill', 'url(#stripe2)')
        .style('stroke-width', 0.5)
        .style('stroke', 'white')
        .style('fill', Global.source1Color)
        .on('click', d => {
          self.clickBar(d.index)
        })





      let source2_tick_g = path2_g.append('g')
        .selectAll('g')
        .data(num_ticks)
        .enter()
        .append('g')
        .attr('transform', d => {
          return 'translate(' + (media_num_scale(d)) + ',' + tick_axis_top + ')'
        })
        .attr('class', 'axis')

      source2_tick_g.append('line')
        .attr('y1', 0)
        .attr('y2', -1 * num_tick_length)
        .style('stroke-width', 1)
        .style('stroke', '#ccc')

      source2_tick_g.append('text')
        .text(d => d)
        .attr('y', -1 * num_tick_length)
        .attr('x', 0)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'bottom')





      let zero_g = svg.append('g')
        .attr('transform', d => {
          return 'translate(' + (view_width / 2) + ',' + tick_axis_top + ')'
        })
        .attr('class', 'axis')


      // zero_g.append('line')
      //   .attr('y1', 0)
      //   .attr('y2', -1 * num_tick_length)
      //   .style('stroke-width', 1)
      //   .style('stroke', '#ccc')

      zero_g.append('text')
        .text(0)
        .attr('y', -1 * num_tick_length)
        .attr('x', 0)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'bottom')


      // let similarity_bar_g = svg.append('g').attr('transform', 'translate(' + (view_width / 2 - similarity_bar_width / 2) + ', 0)')


      // if (tag == 'all') {
      //   var similarity_histogram = Global.timeInfoData['time_slots'].map((d, i) => {
      //     return { 'index': i, 'vector_similarity': Global.calContentCosineSimilarity(d.source1_vector, d.source2_vector) }
      //   })
      // } else {
      //   var similarity_histogram = this.getSimilarityHistogram(timestamps, articles)
      // }
      // // console.log(similarity_histogram)

      // let cs_color_scale = Global.contentSimilarityColorScale
      // let key = 'vector_similarity'

      // if (tag == 'filter') {
      //   cs_color_scale = Global.jaccardSimilarityColorScale
      //   key = 'similarity'
      // }
      // // console.log('????', similarity_histogram)
      // similarity_bar_g
      //   .selectAll('rect')
      //   .data(similarity_histogram)
      //   .enter()
      //   .append('rect')
      //   .attr('class', d => {
      //     return 'similarity_rect bar bar_' + d.index
      //   })
      //   .attr('x', d => {
      //     return 0
      //   })
      //   .attr('y', d => {
      //     d.y = time_scale(timestamps[d.index])
      //     return d.y
      //   })
      //   .attr('width', d => {
      //     return similarity_bar_width
      //   })
      //   .attr('height', d => {
      //     return bar_width
      //   })
      //   .style('fill', d => {
      //     return cs_color_scale(d[key])
      //   })

      // this.similarity_bar_g = similarity_bar_g

      this.addBrush(svg, view_width, view_height + self.bar_width)





      let timeFormat = d3.timeFormat('%m/%d')
      this.timeFormat = timeFormat

      this.original_text = timeFormat(time_range[0]) + '--' + timeFormat(time_range[1])

      svg.append('g').attr('class', 'axis')
        .append('text')
        .text(this.original_text)
        .attr('y', view_height + 10)
        .attr('x', padding.left + view_width / 2)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'hanging')
        .attr('id', 'time_text')



      self.svg = svg

    },
    getTimeStamps(time_range, time_granularity) {
      let begin = time_range[0],
        end = time_range[1],
        end1 = 0,
        end2 = 0,
        timestamps = []


      if (time_granularity == 'day') {
        begin = d3.timeDay.floor(begin)
        // console.log('begin', begin)
        end1 = d3.timeDay.ceil(end)
        end2 = d3.timeDay.floor(end)
        // console.log('end', end1)
        timestamps = d3.timeDay.every(1).range(begin, end1)
      }

      return [begin, end2, timestamps]
    },

    clickBar: function (index) {
      let self = this
      self.path2_g.selectAll('rect.bar').style('opacity', self.brush_opacity)
      self.path2_g.selectAll('rect.' + 'bar_' + index).style('opacity', 1)
      self.path1_g.selectAll('rect.bar').style('opacity', self.brush_opacity)
      self.path1_g.selectAll('rect.' + 'bar_' + index).style('opacity', 1)
      // self.similarity_bar_g.selectAll('rect.bar').style('opacity', self.brush_opacity)
      // self.similarity_bar_g.selectAll('rect.' + 'bar_' + index).style('opacity', 1)

      let t1 = self.timestamps[index],
        t2 = self.timestamps[index + 1]

      Global.brushedTimeRange = [t1, t2]

      self.$store.state.brushTime = Math.random()
    },
    getMediaHistogram(timestamps, source, all_articles) {


      let array = timestamps.map(d => {
        return 0
      })

      let articles = []

      if (source == 'source1') {
        articles = all_articles.filter(d => {
          return d.source == Global.source1name
        })
      } else {
        articles = all_articles.filter(d => {
          return d.source == Global.source2name
        })
      }


      articles.forEach(d => {
        let i = -1
        for (i = 0; i < timestamps.length; i++) {
          if (timestamps[i] <= d.date && timestamps[i + 1] > d.date) {
            array[i]++
            break
          }
        }
        if (i == timestamps.length) {
          array[timestamps.length - 1]++
        }
      })

      let new_array = array.map((d, i) => {
        return { 'index': i, 'num': d }
      })

      return new_array

    },

    getSimilarityHistogram: function (timestamps, articles) {
      let self = this

      let array = timestamps.map(d => {
        return []
      })


      articles.forEach(d => {
        let i = -1
        for (i = 0; i < timestamps.length; i++) {
          if (timestamps[i] <= d.date && timestamps[i + 1] > d.date) {
            array[i].push(d)
            break
          }
        }
        if (i == timestamps.length) {
          array[timestamps.length - 1].push(d)
        }
      })

      let new_array = []

      for (let i = 0; i < array.length; i++) {

        let bias = 0

        if (array[i].length == 0) {
          new_array.push({ 'index': i, 'similarity': 0 })

        } else {
          let filtered_articles = array[i]
          let wordsSet1 = new Set(),
            wordsSet2 = new Set()

          filtered_articles.forEach(article => {
            let words = Global.id2words[article['id']]
            if (article['source'] == Global.source1name) {
              words.forEach(word => {
                wordsSet1.add(word)
              })
            } else {
              words.forEach(word => {
                wordsSet2.add(word)
              })
            }
          })


          if (wordsSet1.size == 0 || wordsSet2.size == 0) {
            bias = 0
          } else {
            let comm = 0
            for (let word of wordsSet1) {
              if (wordsSet2.has(word)) {
                comm++
              }
            }

            bias = comm / (wordsSet1.size + wordsSet2.size - comm)

            // console.log(bias, wordsSet1.size, wordsSet2.size, comm)
          }

          new_array.push({ 'index': i, 'similarity': bias })
        }
      }


      return new_array
    },
    addBrush: function (svg, width, height) {
      let self = this

      let time_scale = self.time_scale

      let time_format = d3.timeFormat('%m/%d')

      let brushY = d3.brushY()
        .extent([
          [0, 0],
          [width, height - self.bar_width]
        ]).on('start', brush_start)
        .on('brush', brush_ing)
        .on("end", brush_end)

      let brush_g = svg.append('g')
        .attr('class', 'brush_g')
        .attr('id', 'time_brush')
        .call(brushY)

      let brush_opacity = 0.3

      self.brush_opacity = brush_opacity

      function brush_start() {
        console.log('brush_start')
        // svg.select('rect.selection').attr('visibility', 'visibile')

        self.path1_g.select('g.frontground')
          .selectAll('rect')
          .style('opacity', brush_opacity)

        self.path2_g.select('g.frontground')
          .selectAll('rect')
          .style('opacity', brush_opacity)

      }


      function brush_ing(event) {
        console.log('brushing ')
        let [y1, y2] = d3.event.selection

        self.path1_g.select('g.frontground')
          .selectAll('rect')
          .style('opacity', d => {
            if (d.y > y1 - self.bar_width / 2 && d.y < y2) {
              console.log('1111', 1)
              return 1
            }
            return brush_opacity
          })

        self.path2_g.select('g.frontground')
          .selectAll('rect')
          .style('opacity', d => {
            // console.log(d.y, y1, y2)
            if (d.y > y1 - self.bar_width / 2 && d.y < y2) {

              console.log('2222', 1)
              return 1
            }
            return brush_opacity
          })

        // self.similarity_bar_g
        //   .selectAll('rect')
        //   .style('opacity', d => {
        //     if (d.y > y1 - self.bar_width / 2 && d.y < y2) {
        //       return 1
        //     }
        //     return brush_opacity
        //   })



        let t1 = d3.timeDay.floor(time_scale.invert(y1)),
          t2 = d3.timeDay.ceil(time_scale.invert(y2 - self.bar_width))
        // t3 = d3.timeDay.ceil(time_scale.invert(y2))

        // console.log(t1, t2, t3)

        Global.timeInfoText = self.timeFormat(t1) + ' - ' + self.timeFormat(t2)
        self.svg.select('#time_text').text(Global.timeInfoText)
      }


      function brush_end() {

        console.log('brush_end')
        // v5 版本的brush，和v6不一样
        if (!d3.event.sourceEvent) {
          console.log("/??")
          return;
        }

        if (!d3.event.selection) {
          console.log('reset timeline')

          self.path1_g.select('g.frontground')
            .selectAll('rect')
            .style('opacity', 1)

          self.path2_g.select('g.frontground')
            .selectAll('rect')
            .style('opacity', 1)

          // self.similarity_bar_g
          //   .selectAll('rect')
          //   .style('opacity', 1)

          Global.brushedTimeRange = null
          self.$store.state.brushTime = Math.random()

          self.svg.select('#time_text').text(self.original_text)

          return
        }

        let [y1, y2] = d3.event.selection




        // svg.select('rect.selection').attr('visibility', 'hidden')


        self.path1_g.select('g.frontground')
          .selectAll('rect')
          .style('opacity', d => {
            // console.log(d)
            // console.log(d.y > y1, d.y < y2)
            if (d.y > y1 - self.bar_width / 2 && d.y < y2) {
              return 1
            }
            return brush_opacity
          })

        self.path2_g.select('g.frontground')
          .selectAll('rect')
          .style('opacity', d => {
            if (d.y > y1 - self.bar_width / 2 && d.y < y2) {
              return 1
            }
            return brush_opacity
          })

        // self.similarity_bar_g
        //   .selectAll('rect')
        //   .style('opacity', d => {
        //     if (d.y > y1 - self.bar_width / 2 && d.y < y2) {
        //       return 1
        //     }
        //     return brush_opacity
        //   })





        let t1 = d3.timeDay.floor(time_scale.invert(y1)),
          t2 = d3.timeDay.ceil(time_scale.invert(y2))

        d3.select(this).transition().call(brushY.move, [time_scale(t1), time_scale(t2)])

        let t1_str = time_format(t1),
          t2_str = time_format(t2)

        // console.log(t1_str, t2_str)

        // console.log(t1, t1_str, t2, t2_str)

        Global.brushedTimeRange = [t1, t2]

        self.$store.state.brushTime = Math.random()
        // console.log(y1, y2)

      }
    },
    switchInteraction: function (type) {
      console.log(type)
      let self = this
      if (type == 'brush') {
        self.show_brush = false
        self.show_click = true
      } else {
        self.show_click = false
        self.show_brush = true
      }

      if (self.show_click) {
        $('#time_brush').hide()
      } else {
        $('#time_brush').show()
      }


    }


    // drawTimeView: function() {
    //   let self = this

    //   let articles = Global[Global['source1']]['articles'].concat(Global[Global['source2']]['articles'])

    //   let event_nodes = this.getEventNodes(1, articles)

    //   console.log(event_nodes)

    //   // "31-Oct-2020 10:17PM"
    //   // const parseTime = d3.timeParse("%d-%B-%Y %H:%M a")
    //   const parseTime = d3.timeParse("%d-%b-%Y %H:%M%p")

    //   articles.forEach(d => {
    //     d.published_date = parseTime(d.published)
    //   })

    //   let time_range = d3.extent(articles, d => {
    //     // d.published = parseTime(d.published)
    //     // return parseTime(d.published)
    //     return d.published_date
    //   })

    //   articles.sort((a, b) => {
    //     return a.published_date - b.published_date
    //   })

    //   // console.log(articles[50])
    //   // 

    //   // console.log(time_range)



    //   let time_granularity = 'day'

    //   let time_info = this.getTimeStamps(time_range, time_granularity)
    //   console.log(time_info)

    //   let begin = time_info[0],
    //     end = time_info[1],
    //     timestamps = time_info[2]

    //   console.log('all article', d3.sum(event_nodes, d => d.articles.length))

    //   event_nodes.forEach(d => {
    //     d['num_array'] = self.getNumArray(d.articles, timestamps)
    //     // console.log(d3.sum(d['num_array'].slice(0, 5)))
    //   })

    //   let max_event_article = d3.max(event_nodes, d => {
    //     return d3.max(d['num_array'], d => d.num)
    //   })

    //   // draw elelements
    //   // 
    //   $(self.id).empty()

    //   let height = $(self.id).height(),
    //     width = $(self.id).width(),
    //     padding = { 'left': 30, 'top': 10, 'right': 20, 'bottom': 30 }

    //   let view_width = width - padding.left - padding.right,
    //     view_height = height - padding.top - padding.bottom

    //   let y_scale = d3.scaleSqrt().domain([max_event_article, 0]).range([0, view_height])

    //   let x_scale = d3.scaleTime().domain([begin, end]).range([0, view_width])

    //   let svg = d3.select(self.id).append('svg')
    //     .attr('width', width)
    //     .attr('height', height)
    //     .append('g')
    //     .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')

    //   self.svg = svg

    //   let event_g = svg.append('g')
    //     .selectAll('g')
    //     .data(event_nodes)
    //     .enter()
    //     .append('g')


    //   event_g.append('path')
    //     .attr('d', d => {
    //       let points = d.num_array.map((d, i) => {
    //         return [x_scale(timestamps[d.index]), y_scale(d.num)]
    //       })
    //       return 'M' + points.join('L')
    //     })
    //     .style('fill', 'none')
    //     .style('stroke-width', 1)
    //     .style('stroke', 'gray')

    //   event_g.selectAll('circle')
    //     .data(d => d.num_array)
    //     .enter()
    //     .append('circle')
    //     .attr('r', 2)
    //     .attr('cx', (d, i) => {
    //       return x_scale(timestamps[d.index])
    //     })
    //     .attr('cy', d => {
    //       return y_scale(d.num)
    //     })
    //     .style('fill', d => {
    //       if (d.num > 0) return 'gray'
    //       return 'white'
    //     })
    //     .style('opacity', d => {
    //       if (d.num > 0) return 0.8
    //       return 0
    //     })
    //     .append('title')
    //     .text(d => d.num)

    //   // x-axis 
    //   // 
    //   let ticks = d3.timeDay.every(10).range(begin, end)

    //   // console.log(ticks)
    //   ticks = ticks.slice(0, ticks.length - 1)

    //   ticks.push(end)

    //   const xAxis = d3.axisBottom(x_scale).tickValues(ticks).tickFormat(d3.timeFormat('%Y/%m/%d')).tickSize(2)
    //   const yAxis = d3.axisLeft(y_scale).ticks(5).tickSize(2)

    //   svg.append("g")
    //     .attr('class', 'axis')
    //     .attr("transform", "translate(0," + view_height + ")")
    //     .call(xAxis)

    //   svg.append("g")
    //     .attr('class', 'axis')
    //     .call(yAxis)

    // },

    // getNumArray(articles, timestamps) {
    //   let array = timestamps.map(d => {
    //     return 0
    //   })

    //   articles.forEach(d => {
    //     for (let i = 0; i < timestamps.length - 1; i++) {
    //       if (timestamps[i] <= d.published_date && timestamps[i + 1] > d.published_date) {
    //         array[i]++
    //         break
    //       }
    //     }
    //   })

    //   let new_array = array.map((d, i) => {
    //     return { 'index': i, 'num': d }
    //   })

    //   let start_index = 0,
    //     end_index = new_array.length - 1

    //   while (new_array[start_index]['num'] == 0) {
    //     start_index++
    //     // console.log(start_index)
    //   }

    //   while (new_array[end_index]['num'] == 0) {
    //     end_index--
    //     // console.log(end_index)
    //   }


    //   // console.log(array)

    //   return new_array.slice(start_index, end_index + 1)
    // },

    // getEventNodes: function(depth, articles) {


    //   let _root = Global.articlesClusters['root']

    //   let parent = Global.articlesClusters['parent']

    //   let children = Global.articlesClusters['children']

    //   let event_nodes = []

    //   goTree(_root, 0)


    //   function goTree(rt, d) {
    //     if (d == depth) {
    //       event_nodes.push({ 'id': rt, 'articles': [] })
    //     } else {
    //       children[rt].forEach(node => {
    //         goTree(node, d + 1)
    //       })
    //     }
    //   }

    //   event_nodes.forEach(node => {
    //     getArticle(node['articles'], node['id'])
    //   })


    //   function getArticle(array, id) {
    //     if (children[id].length == 0) {
    //       array.push(articles[id])
    //     } else {
    //       children[id].forEach(node => {
    //         getArticle(array, node)
    //       })
    //     }
    //   }

    //   return event_nodes


    // },

  }
}

</script>
<style>
#timeline {
  position: absolute;
  width: 100%;
  height: 100%;
}

#timeline_content {

  position: absolute;
  width: 100%;
  top: 25px;
  bottom: 0px;

}

.background {
  cursor: pointer;
}

.frontground {
  cursor: pointer;
}

.axis text {
  font-size: 0.7rem;
  font-family: Roboto !important;
}

rect.selection {
  fill: #ccc;
  opacity: 0.3
}

.axis line {
  stroke: #ccc;
  color: #ccc;
}

.axis path {
  stroke: #ccc;
  color: #ccc;
}
</style>
