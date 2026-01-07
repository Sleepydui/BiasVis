<template>
  <div id="overview">
    <div id='overview_inner'>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';


import { generateHexagon } from './js/generate_hexagon.js'

import { forceLayout } from './js/layout.js'

import { placeSubevents } from './js/place_subevents.js'

import { getEventNodes } from './js/get_event_nodes.js'

export default {
  name: 'Overview',
  data() {
    return {
      news_array: 0,
      div_id: "#overview_inner",
      color1: '#29abe2',
      color2: '#cfb2d3',
      radius: 20,
      steps: 3
    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida']),
  },

  mounted: function() {
    // this.drawHexagonMap()
    if (Global.alldata != undefined) {
      this.drawHexagonMap()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      // this.drawOverview()
      this.drawHexagonMap()
    }
  },
  methods: {

    drawOverview: function() {

      let self = this
      let dataset = 'debate'; // debate, cctv, vastchallenge

      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 10, 'top': 70, 'right': 10, 'bottom': 10 }


      width = height = Math.min(width, height)

      let view_width = width - padding.left - padding.right,
        view_height = height - padding.top - padding.bottom

      let source1 = Global.alldata[0]
      let source2 = Global.alldata[1]



      let articles = source1.articles.concat(source2.articles)

      // console.log(articles)

      let x_range = d3.extent(articles, d => d.pos[0]),
        y_range = d3.extent(articles, d => d.pos[1])


      console.log(x_range, y_range)

      let scale = Math.min(view_width / (x_range[1] - x_range[0]), view_height / (y_range[1] - y_range[0]))

      articles.forEach(d => {
        let x = (d.pos[0] - x_range[0]) * scale,
          y = (d.pos[1] - y_range[0]) * scale

        d.pos2 = [x, y]
      })

      let source2color = {}
      source2color[source1['source']] = self.color1
      source2color[source2['source']] = self.color2


      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')

      let c1 = d3.interpolateHsl(d3.rgb(self.color1).darker(), "white")
      let c2 = d3.interpolateHsl(d3.rgb(self.color2).darker(), "white")
      let c3 = d3.interpolateHsl(d3.rgb('red').darker(), "white")

      let mark = {}
      articles.forEach(d => {
        let label = parseInt(d.label);
        if (label in mark)
          mark[label] += 1
        else
          mark[label] = 1
      })
      let labels = Object.keys(mark);
      let color = d3.scaleOrdinal()
        .domain(labels)
        .range(d3.schemeCategory10)



      svg.append('g')
        .selectAll('circle')
        .data(articles)
        .enter().append('circle')
        .attr('cx', d => d.pos2[0])
        .attr('cy', d => d.pos2[1])
        .attr('r', 2)
        .style('fill', d => {
          let label = parseInt(d.label);
          return color(label);
        })
        .style('opacity', d => {
          // return 1
          return 0.5
        })
        .append('title')
        .text(d => {
          if (dataset == 'vastchallenge')
            return d.source + '\n' + d.title + '\n' + d.published + '\n' + d.content
          else if (dataset == 'debate')
            return 'source:' + d.source + '\n\n' + 'title:' + d.title + '\n\n' + 'published:' + d.published + '\n\n' + 'url:' + d.url + '\n\n' + 'entities:' + d.entities + '\n\n' + 'content:' + d.content
        })

    },

    drawHexagonMap: function() {

      let self = this

      $(self.div_id).empty()

      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 10, 'top': 10, 'right': 10, 'bottom': 10 }


      Global.dx = self.radius * Math.sin(Math.PI / 3)
      Global.dy = self.radius / 2


      // width = height = Math.min(width, height)

      let view_width = width - padding.left - padding.right,
        view_height = height - padding.top - padding.bottom



      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      this.svg = svg

      // generateHexagon(svg)
      // 
      // 
      // 
      // 
      // let event_nodes = d3.range(0, 8).map((d, i) => {
      //   return { 'article_num': Math.floor(Math.random() * 15 + 2), 'cluster_id': i }
      // })


      let event_nodes = getEventNodes(Global.articlesClusters['root'])

      console.log(event_nodes)

      let x_num = Math.floor(view_width / (self.radius * Math.sin(Math.PI / 3) * 2)),
        y_num = Math.floor(view_height / (self.radius * 1.5))

      generateHexagon(svg, x_num, y_num, self.radius)

      // 六边形面积


      event_nodes.forEach(d => {
        d.radius = Math.sqrt(d.subevents.length) * self.radius
      })


      Global.event_nodes = event_nodes
      Global.svg = svg


      forceLayout(svg, view_width, view_height, event_nodes, placeSubevents, self.drawOccupiedCells)


      // let divergingColor = d3.scaleLinear().domain([-1, 1]).range([d3.interpolatePiYG(0), d3.interpolatePiYG(1)])

      // let events = d3.range(0, 15).map(d => {
      //   let subevents = d3.range(Math.floor(d3.randomUniform(2, 15)())).map(dd => {
      //     return { 'mediaA': Math.floor(d3.randomUniform(2, 10)()), 'mediaB': Math.floor(d3.randomUniform(2, 10)()), 'clusters': [] }
      //   })

      //   return { 'value': Math.random(), 'subevents': subevents }
      // })




      // let start_index = 10

      // for (let i = 0; i < events.length; i++) {
      //   let index = start_index + Math.floor(events[i].value * 20)
      //   for (let j = 0; j < events[i].subevents.length; j++) {
      //     events[i].subevents[j].polygon = polygons[index]
      //     index = index + 1
      //   }
      //   start_index = index
      // }

      // console.log('events', events)

      // let event_g = svg.selectAll("g")
      //   .data(events)
      //   .enter()
      //   .append("g")


      // event_g.selectAll("path")
      //   .data(d => d.subevents)
      //   .enter()
      //   .append("path")
      //   .attr('d', d => {
      //     return 'M' + d.polygon.coordinates_2.join('L')
      //   })
      //   .style('fill', d => {
      //     return 'steelblue'
      //     // return divergingColor((d.mediaA - d.mediaB) / 10)
      //   })



    },

    drawOccupiedCells: function(cells) {

      let self = this

      let svg = self.svg

      let event_nodes = Global.event_nodes

      for (let i = 0; i < event_nodes.length; i++) {
        for (let j = 0; j < event_nodes.length; j++) {

        }
      }

      const fillColour = d3.scaleOrdinal(d3.schemeCategory10)

      svg.append('g')
        // .attr('transform', 'translate(250, 250)')
        .selectAll('path')
        .data(cells)
        .enter()
        .append('path')
        .attr('d', d => {
          let p = Global.polygons_array[d.index]
          let points = p.grids.map(d => {
            return [d[0] * Global.dx, d[1] * Global.dy]
          })
          return 'M' + points.join('L') + 'Z'
        })
        .style('fill', d => {
          return fillColour(d.cluster_id)
        })
        .style('stroke', 'gray')
        .style('opacity', 0.8)
    }



  }

}

</script>
<style>
#overview_inner {
  position: absolute;
  width: 100%;
  height: 100%;
}

</style>
