<template>
  <div id="overview">
    <div class="view_header">
      Map View
      <div style="display: inline-block; margin-left: 50px;">
        <span style="font-weight: 800; cursor: pointer;" @click="refresh">
          <i class="el-icon-refresh-right"></i>
        </span>
      </div>
      <span style="font-size: 12px; font-weight: 500; color: #303133; margin-left: 30px;">
        Aggr.
      </span>
      <div style="display: inline-block; margin-left: 5px; width: 80px">
        <el-slider style="height: 22px; font-size: 9px; line-height: 10px; margin-top: -23px;" v-model="radius"
          :show-tooltip="true" :min="min" :max="max" @change="changeRadius"></el-slider>
      </div>
      <span style="font-size: 12px; font-weight: 500; color: #303133; margin-left: 20px;">
        Layout
      </span>
      <div style="display: inline-block; margin-left: 5px; width: 60px; font-size: 11px;">
        <select id="layout_select" name="my-select" style="color: #303133; padding: 1px; border: 0.5px solid #eee">
          <option value="axis" selected>axis</option>
          <option value="sim.">sim.</option>
        </select>
      </div>
      <span style="font-size: 12px; font-weight: 500; color: #303133; margin-left: 10px;">
        Glyph
      </span>
      <div style="display: inline-block; margin-left: 5px; width: 60px; font-size: 11px;">
        <select id="glyph_select" name="my-select" style="color: #303133; padding: 1px; border: 0.5px solid #eee">
          <option value="source" selected>source</option>
          <option value="topic">topic</option>
        </select>
      </div>
      <span style="font-size: 12px; font-weight: 500; color: #303133; margin-left: 10px;">
        Text
      </span>
      <div style="display: inline-block; margin-left: 5px; width: 60px; font-size: 11px;">
        <select id="text_select" name="my-select" style="color: #303133; padding: 1px; border: 0.5px solid #eee">
          <option value="keyword" selected>keyword</option>
          <!-- <option value="person">person</option> -->
          <option value="null">null</option>
        </select>
      </div>
      <!-- <div style="margin-left: 350px; width: 100px; position: absolute; top: 0px;">
        <el-switch class="my-switch" style="font-size: 10px;" v-model="map_mode" active-color="#cccccc" inactive-color="#cccccc" active-text="Proj." inactive-text="Axis" @change="changeMapLayout">
        </el-switch>
      </div> -->
      <!-- <div style="margin-left: 510px; width: 100px; position: absolute; top: 0px;">
        <el-switch class="my-switch" style="font-size: 9px;" v-model="hexagon_mode" active-color="#cccccc" inactive-color="#cccccc" active-text="Topic" inactive-text="Source" @change="changeHexagonMode">
        </el-switch>
      </div> -->
    </div>
    <!--     <div id="overview_left">
    </div> -->
    <div id='overview_main'>
    </div>
    <div id='selection_info' style="text-align: left; " v-show="false">
      <div style="display: inline-block; width: 65%; font-size: 0.8rem;">
        <el-row>
          <el-col :span="12">
            <div class="grid-content"> {{ source1 }} : {{ source1_num }}</div>
          </el-col>
          <el-col :span="12">
            <div class="grid-content"> {{ source2 }} : {{ source2_num }}</div>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <div class="grid-content"> {{ hexagon_name }} : {{ hexagon_num }}</div>
          </el-col>
          <el-col :span="12">
            <div class="grid-content"> Topics: {{ topic_num }}</div>
          </el-col>
        </el-row>
      </div>
      <div style="display: inline-block; float: right">
        <img src="static/glyph.svg" style="width: 0px; height: 0px" id='legend'>
      </div>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

import {
  generateHexagon,
  getClosestCell,
  calHexagonPosition,
  getTopText,
  getEntitiesPositions
} from './hexagon/hexagon.js'


import { calTopicsNodesPosition } from './hexagon/topicnodes.js'


import { processNodesTopics, processNodesTopicsWithArticles } from './topic/process.js'

export default {
  name: 'Overview',
  data() {
    return {
      news_array: 0,
      div_id: "#overview_main",
      color1: '#29abe2',
      color2: '#cfb2d3',
      steps: 3,
      area_border_color: '#bbb',
      area_border_color2: '#ddd',
      zoom_value: 2,
      max_zoom: 6,
      min_zoom: 1,
      selectedEntities: [],
      timeInfo: [],
      mediaInfo: [],
      threshold: 1,
      path_min: 1,
      path_max: 10,
      min: 6,
      max: 40,
      radius: 18,
      map_mode: 'sim.',
      hexagon_mode: 'source',
      source1: '',
      source1_num: '',
      source2: '',
      source2_num: '',
      hexagon_name: 'Hexagons',
      hexagon_num: 10,
      topic_num: 9,
      article_info: '',
      event_info: '',
      text_mode: 'keyword'

    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida', 'selectEntity', 'adjustKeywords', 'filterArticles', 'refreshView', 'mouseOverTopic', 'mouseOutTopic']),
  },

  mounted: function () {

    let self = this

    $('#legend').css('width', $('#selection_info').width() / 3 + 'px')
    $('#legend').css('height', $('#selection_info').width() / 6 + 'px')

    let layout_selector = document.getElementById('layout_select')

    layout_selector.addEventListener('change', function () {
      if (self.map_mode != this.value) {
        self.map_mode = this.value
        self.changeMapLayout()
      }
    })

    let glyph_selector = document.getElementById('glyph_select')

    glyph_selector.addEventListener('change', function () {
      if (self.hexagon_mode != this.value) {
        self.hexagon_mode = this.value
        self.changeHexagonMode()
      }
    })

    let text_selector = document.getElementById('text_select')

    text_selector.addEventListener('change', function () {
      if (self.text_mode != this.value) {
        self.text_mode = this.value
        self.changeTextMode()
      }
    })


    if (Global.hTree != undefined) {
      this.drawHexagonMap()
    }
  },

  watch: {
    getTwoNewsMeida: function () {
      if (Global.data_name == 'unrest') {
        this.radius = 22
      }
      console.log(this.radius)
      this.drawHexagonMap()
    },
    mouseOverTopic: function () {
      this.svg.selectAll('.entities_g').style('opacity', 0.2)
      this.svg.selectAll('.entities_g_topic' + Global.mouseOverTopic).style('opacity', 1)
      this.svg.selectAll('.topic').style('opacity', 0.2)
      this.svg.selectAll('.topic_' + Global.mouseOverTopic).style('opacity', 1)
      this.svg.selectAll('.border').style('stroke-opacity', 0.1)
      this.svg.selectAll('.border_' + Global.mouseOverTopic).style('stroke-opacity', 1)
      this.hexagon_num = $('.topic_' + Global.mouseOverTopic).length
      this.topic_num = 1
    },
    mouseOutTopic: function () {
      this.svg.selectAll('.topic').style('opacity', 1)
      this.svg.selectAll('.border').style('stroke-opacity', 1)
      this.svg.selectAll('.entities_g').style('opacity', 1)
      this.topic_num = this.topicsNodesArray.length
      this.hexagon_num = $('.topic').length
    },

    filterArticles: function () {

      if (Global.filterSource == 'mouseOverTopic') {
        return
      }
      if (Global.filterSource == 'mouseOutTopic') {
        return
      }

      if (Global.filterSource != 'hexagon') {
        this.source1_num = Global.map_source1_num
        this.source2_num = Global.map_source2_num
        this.dealWithNewArticles()
      }
    }
  },
  methods: {

    drawHexagonMap: function (argument) {
      // return 
      let self = this

      // 这个map应该是hierarchical 的。。。。。。
      // 

      $(self.div_id).empty()

      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 30, 'top': 25, 'right': 20, 'bottom': 30 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      Global.articleNumberThre = 0

      if (Global.data_name == 'unrest') {
        self.radius = 17
      }

      // 过滤后，太小的cell不画了


      Global.clickedHexagon = false

      this.view_width = view_width
      this.view_height = view_height

      // this.canvas_size = Math.min(this.view_width, this.view_height)
      this.canvas_size = 800

      let scale = Math.min(this.view_width, this.view_height) / this.canvas_size

      Global.canvasScale = scale

      let svg = d3.select(self.div_id).append('svg')
        .attr('id', 'svg_element')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('class', 'canvas')
        .attr('transform', 'translate(' + (padding.left) + ',' + (padding.top) + ')' + ' scale(' + scale + ')')


      var marker = svg
        .append("marker")
        .attr("id", "arrowhead")
        .attr("viewBox", "0 0 8 8")
        .attr("refX", 4)
        .attr("refY", 4)
        .attr("markerWidth", 8)
        .attr("markerHeight", 8)
        .attr("orient", "auto")

      // Append a path element for the arrowhead
      marker.append("path")
        .attr("d", "M2,2 L6,4 L2,6 L4,4 L2,2")
        .attr("fill", "#b8b8b8")

      this.svg = svg
      this.coastline_g = svg.append('g').attr('id', 'coastline')
      this.path_g = svg.append('g').attr('id', 'path_g')
      this.map_svg = svg.append('g').attr('id', 'map_g')
      this.axis_g = svg.append('g').attr('id', 'axis_g')
        .attr('transform', 'translate(-3, 4)') // 放置六边形贴在轴上

      this.border_g = svg.append('g').attr('id', 'border_g')

      this.coastline_person_g = svg.append('g').attr('id', 'coastline_person')
      this.entity_g = svg.append('g').attr('id', 'entity_g')



      this.wordCanvas = document.createElement("canvas")
      this.wordCanvas.width = this.view_width
      this.wordCanvas.height = this.view_height
      this.source1_num = Global.hTree['source1_num']
      this.source2_num = Global.hTree['source2_num']
      this.source1 = Global.source1
      this.source2 = Global.source2
      this.topic_num = Global.topic_num

      Global.wordCanvas = this.wordCanvas


      Global.nodesGroups = []

      this.genHexagons()

      let leafNodes = this.getLeafNodes(Global.hTree)
      console.log('leafNodes', leafNodes)

      // return 

      let nodes = processNodesTopics(self, leafNodes)

      this.calAxisPosition(nodes, 'all')

      this.hexagon_nodes = nodes

      this.event_num = nodes.length

      // this.drawTwoAxis()
      calTopicsNodesPosition(this, Global.articleIds, this.mapLayoutCallBack)
      // this.drawFunctions(nodes, 'all')
      this.nodes = nodes

      // this.map_mode = 'sim.'
      // this.changeMapLayout()


      // calTopicsNodesPosition(this, this.mapLayoutCallBack)


      this.addZoom()
    },

    addZoom: function () {
      let self = this
      let svg_element = d3.select(self.div_id).select('#svg_element')
      const zoom = d3.zoom()
        .scaleExtent([Global.canvasScale - 0.1, 8])
        .on("zoom", function () {
          self.svg.attr("transform", d3.event.transform);
        })
      
      svg_element.style("transform-origin", "center");
      svg_element.call(zoom)
    },

    drawFunctions: function (leafNodes, tag) {
      let back_data = calHexagonPosition(this, leafNodes, tag)

      let hexagons = back_data['hexagons']
      let borders = back_data['borders']

      this.path_g.selectAll('*').remove()

      this.drawHexagons(hexagons)
      this.drawBorders(borders)
      // this.drawEntities()
      // this.drawTwoAxis()

      this.article_info = Global.source1 + ': ' + this.source1_num + ' ' + Global.source2 + ': ' + this.source2_num
      this.event_info = 'Hexagons: ' + this.event_num + ' ' + 'Topics: 9'
    },

    dealWithNewArticles: function () {
      let self = this
      let leafNodes = this.getLeafNodes(Global.hTree)
      let tag = 'all'
      let nodes = []
      let articles = Global.articleIds
      Global.nodesGroups = []

      if (Global.filteredArticles != null) {
        // nodes = processNodesTopicsWithArticles(self, leafNodes, Global.filteredArticles)
        articles = Global.filteredArticles.map(d => d[0])
        tag = 'part'
      } else {
        // nodes = processNodesTopics(self, leafNodes)
      }

      // console.log('nodes', nodes)

      // this.calAxisPosition(nodes, tag)

      if (this.map_mode == 'sim.') {
        calTopicsNodesPosition(this, articles, this.mapLayoutCallBack, tag)
      } else {
        this.drawFunctions(nodes, tag)
      }
      this.nodes = nodes

      this.hexagon_num = this.nodes.length


      // if (Global.filteredArticles != null) {
      //   if (self.map_mode == 'sim.') {
      //     calTopicsNodesPosition(this, Global.filteredArticles, this.mapLayoutCallBack)
      //   }
      // } else {
      //   if (self.map_mode == 'sim.') {
      //     calTopicsNodesPosition(this, Global.articleIds, this.mapLayoutCallBack)
      //   }
      // }

    },

    calAxisPosition: function (nodes, tag) {

      let self = this
      let source_scale = ''
      if (tag == 'all') {
        let source1_max = d3.max(nodes, d => d.source1_num)
        // let source1_scale = d3.scaleLinear().domain([0, source1_max]).range([0, 1])
        let source2_max = d3.max(nodes, d => d.source2_num)
        let max_num = Math.max(source1_max, source2_max)
        source_scale = d3.scaleLinear().domain([0, max_num * 0.5, max_num]).range([0, self.canvas_size * 0.7, self.canvas_size]).nice()
        //source_scale = d3.scaleLinear().domain([0, max_num]).range([0, self.canvas_size]).nice()
        self.source_scale = source_scale
        self.y_scale = d3.scaleLinear().domain([max_num, max_num * 0.5, 0]).range([0, self.canvas_size * 0.3, self.canvas_size]).nice()
      } else {
        // source_scale = self.source_scale
        let source1_max = d3.max(nodes, d => d.source1_num)
        // let source1_scale = d3.scaleLinear().domain([0, source1_max]).range([0, 1])
        let source2_max = d3.max(nodes, d => d.source2_num)
        let max_num = Math.max(source1_max, source2_max)
        source_scale = d3.scaleLinear().domain([0, max_num * 0.5, max_num]).range([0, self.canvas_size * 0.7, self.canvas_size]).nice()
        //source_scale = d3.scaleLinear().domain([0, max_num]).range([0, self.canvas_size]).nice()
        self.source_scale = source_scale
        self.y_scale = d3.scaleLinear().domain([max_num, max_num * 0.5, 0]).range([0, self.canvas_size * 0.3, self.canvas_size]).nice()
        // self.drawTwoAxis(source_scale)
      }

      nodes.forEach(d => {
        d.x = source_scale(d.source2_num)
        d.y = source_scale(d.source1_num)
      })

    },


    drawTwoAxis: function () {

      let self = this
      let svg = self.axis_g
      let scale = self.source_scale

      svg.selectAll('*').remove()

      let max_num = scale.domain()[2]

      let ticks = d3.range(1, max_num + 1).filter(d => d % 2)

      // console.log(ticks)
      let x_axis = d3.axisBottom().scale(scale).tickSize(0).tickValues(ticks)

      let x_axis_g = svg.append('g')
        .attr('transform', 'translate(0, ' + self.canvas_size + ')')
        .attr('class', 't-axis')
        .call(x_axis)

      x_axis_g.selectAll('text').attr('x', d => {
        return -1 * (scale(+d) - scale((+d) - 1)) / 2
      })

      for (let i = 0; i <= max_num; i++) {
        x_axis_g.append('line')
          .attr('x1', scale(i))
          .attr('x2', scale(i))
          .attr('y1', 0)
          .attr('y2', -3)
      }




      let x_text = x_axis_g.append('text')
        .attr('x', self.canvas_size - 8)
        .attr('y', -30)

      x_text.append('tspan')
        .text('#article by')
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'bottom')
        // .style('fill', Global.source2Color)
        .style('fill', '#212529')
        // .style('fill-opacity', 0.6)
        // .style('font-weight', 'bold')
        .style('font-size', '0.9rem')
        .style('font-family', 'Roboto')

      x_text.append('tspan')
        .text(Global.source2)
        .attr('x', self.canvas_size - 5)
        .attr('dy', 20)
        .style('fill', '#212529')
        // .style('fill-opacity', 0.6)
        // .style('font-weight', 'bold')
        .style('font-size', '0.9rem')
        .style('font-family', 'Roboto')



      let y_axis = d3.axisLeft().scale(self.y_scale).tickSize(0).tickValues(ticks)

      let y_axis_g = svg.append('g')
        .attr('class', 't-axis')
        .call(y_axis)

      y_axis_g.selectAll('text').attr('y', d => {
        return -1 * (scale(+d) - scale((+d) + 1)) / 2
      })
        .attr('alignment-baseline', 'center')

      for (let i = 0; i <= max_num; i++) {
        y_axis_g.append('line')
          .attr('y1', self.y_scale(i))
          .attr('y2', self.y_scale(i))
          .attr('x1', 0)
          .attr('x2', -3)
      }

      y_axis_g.append('text')
        .attr('x', 3)
        .attr('y', 5)
        .attr('alignment-baseline', 'bottom')
        .attr('text-anchor', 'start')
        .text('#article by ' + Global.source1)
        // .style('font-weight', 'bold')
        .style('fill', '#212529')
        // .style('fill-opacity', 0.6)
        .style('font-size', '0.9rem')
        .style('font-family', 'Roboto')
    },

    genHexagons: function () {
      let self = this

      let radius = self.radius

      let x_num = Math.floor(self.canvas_size / (radius * Math.sin(Math.PI / 3) * 2)) + 5,
        y_num = Math.floor(self.canvas_size / (radius * 1.5)) + 5

      // console.log(x_num, y_num)

      Global.x_num = x_num
      Global.y_num = y_num

      generateHexagon(self, x_num, y_num)

      Global.dx = radius * Math.sin(Math.PI / 3)
      Global.dy = radius / 2
    },

    drawHexagons: function (hexagons) {

      let self = this

      this.map_svg.selectAll('*').remove()

      let svg = this.map_svg


      // console.log('hexagon', hexagons)

      let hexagon_g = svg.selectAll('g')
        .data(hexagons)
        .enter()
        .append('g')
        .attr('transform', d => {
          let x = d.hexagon.cx * Global.dx
          let y = self.canvas_size - d.hexagon.cy * Global.dy
          return 'translate(' + x + ',' + y + ')'
        })
        // .style('opacity', 0.2)
        .attr('class', d => {
          return 'hexagon_g topic topic_' + d.node.keyTopic
        })
        .attr('id', d => d.node.id)
        .on('click', function (d) {
          if (self.judgeInteraction(d.node)) {
            // svg.selectAll('.coverage' + d.node.id).style('filter', 'url(#dropshadow)')
            Global.selectedHexagonArticles = d.node.articles.map(d => {
              return Global.articleDetails[d]
            })
            Global.clickedHexagon = true

            Global.clonedHexagon = d3.select(this.cloneNode(true))
            self.$store.state.selectHexagon = Math.random()
          }
        })
        .on('mouseover', d => {
          if (self.judgeInteraction(d.node)) {
            svg.selectAll('.coverage').style('filter', '')
            svg.selectAll('.coverage' + d.node.id).style('filter', 'url(#dropshadow)')
            Global.filteredArticles = d.node.articles.map(d => {
              return Global.articleDetails[d]
            })
            self.hexagon_num = 1
            self.topic_num = 1
            console.log(d.node.source1_num, d.node.source2_num)
            self.source1_num = d.node.source1_num
            self.source2_num = d.node.source2_num
            self.$store.state.mouseOverHexagon = Math.random()
          }
        })
        .on('mouseout', d => {
          if (self.judgeInteraction(d.node)) {
            svg.selectAll('.coverage').style('filter', '')
            self.hexagon_num = self.hexagon_nodes.length
            self.topic_num = 8
            self.source1_num = Global.map_source1_num
            self.source2_num = Global.map_source2_num
            Global.filteredArticles = null
            self.$store.state.mouseOutHexagon = Math.random()
          }
        })

      let r_scale = self.r_scale

      let sqrt3 = Math.sin(Math.PI / 3)

      let hexagonGrids = [
        [0, -1],
        [sqrt3, -0.5],
        [sqrt3, 0.5],
        [0, 1],
        [-1 * sqrt3, 0.5],
        [-1 * sqrt3, -1 * 0.5]
      ]


      hexagon_g.append('path')
        .attr('d', d => {
          let points = Global.hexagonGrids.map(p => {
            return [p[0] * self.radius, p[1] * self.radius]
          })
          return 'M' + points.join('L') + 'Z'
        })
        .style('fill', 'white')
        .style('stroke', 'white')

      hexagon_g.append('path')
        .attr('d', d => {
          let points = Global.hexagonGrids.map(p => {
            return [p[0] * self.radius, p[1] * self.radius]
          })
          return 'M' + points.join('L') + 'Z'
        })
        .style('fill', (d, i) => {
          // return Global.divergingWordColor(d.node.source1_num / d.node.article_num)
          // if (Math.abs(d.node.source1_num - d.node.source2_num) <= 1) {
          //   return Global.topicColorScale(d.node.keyTopic)
          // }
          // 
          // console.log(d.node.keyTopicPercent)
          // 主题集中一些，同时文章差距少一些
          return '#ffffff'
          if (d.node.keyTopicPercent > 0.7 && Math.abs(d.node.source1_num - d.node.source2_num) / (d.node.source1_num + d.node.source2_num) < 0.4 && (d.node.source1_num + d.node.source2_num > 4)) {
            return Global.topicColorScale(d.node.keyTopic)
          }
          return '#ffffff'
          // return Math.floor(Math.random() * 10) % 3 == 0 ? Global.topicColorScale(d.node.keyTopic):'#e8e8e8'
          // return Global.topicColorScale(d.node.keyTopic)
        })
        .style('stroke', (d, i) => {
          return '#cccccc'
        })
        .style('stroke-width', 0.5)
        .style('fill-opacity', 0.3)


      let main_topics = {}

      let hexagon_glyph = hexagon_g.append('g').attr('class', 'hexagon_glyph_g')
        .attr('opacity', d => {
          if (d.node.source1_num + d.node.source2_num > Global.articleNumberThre) {
            return 1
          } else return 0
        })
      // .attr('d', d => {

      //   let r = r_scale(d.node.article_num)

      //   let points = hexagonGrids.map(p => {
      //     return [p[0] * r, p[1] * r]
      //   })
      //   return 'M' + points.join('L') + 'Z'
      // })

      hexagon_glyph.selectAll('g')
        .data(d => {
          return self.getPaths(d.node, r_scale, 'source')
        })
        .enter()
        .append('g')
        .attr('transform', (d, i) => {
          if (i == 0) {
            return 'translate(-1, 0)'
            // 半圆之间分开一些
          } else {
            return 'translate(1, 0)'
          }

        })
        .append('path').attr('d', d => {
          if (d[0] == 0) return ''
          return d3.arc()
            .innerRadius(d[5] / 2)
            .outerRadius(d[0])
            .startAngle(d[1])
            .endAngle(d[2])
            .cornerRadius(0)()
          // return d3.arc()
          //   .innerRadius(d[0] / 2)
          //   .outerRadius(d[0])
          //   .startAngle(d[1])
          //   .endAngle(d[2])
          //   .cornerRadius(0)()
        })
        .attr('class', d => {
          return 'coverage' + ' coverage' + d[4]
        })
        .style('fill', (d, i) => {
          return Global.topicColorScale(d[3])
        })
        .style('stroke-width', 0)
        .style('stroke', 'white')
        .style('opacity', d => {
          if (d[0] == 0) return 0
          return 1
        })



    },

    getPaths: function (node, scale, type) {
      let self = this
      let s = 0
      let angles = []
      if (type == 'source') {
        // angles.push([r, 0.2, Math.PI * 2 * node.source1_num / node.article_num, node.keyTopic, node.id])
        // angles.push([r, 0.2 + Math.PI * 2 * node.source1_num / node.article_num, Math.PI * 2, node.keyTopic, node.id])
        // 半圆的坐标是source1，分为左右
        let r1 = scale(node.source1_num)
        let r2 = scale(node.source2_num)
        angles.push([r1, Math.PI, Math.PI * 2, node.keyTopic, node.id, Math.min(r1, r2)])
        angles.push([r2, 0, Math.PI, node.keyTopic, node.id, Math.min(r1, r2)])

      } else {
        let r = scale(node.article_num)
        let topics = node.topics
        let sum_t = d3.sum(topics, d => d[1])
        for (let i = 0; i < topics.length; i++) {
          angles.push([r, s / sum_t * Math.PI * 2, (s + topics[i][1]) / sum_t * Math.PI * 2, topics[i][0], node.id])
          s = s + topics[i][1]
        }
      }
      // console.log(angles)

      return angles
    },

    changeTextMode: function () {
      let self = this
      let mode = self.text_mode

      if (mode == 'null') {
        self.entity_g.selectAll('*').remove()
      } else {
        Global.entitiesGroups = []
        Global.nodesGroups.forEach(d => {
          Global.entitiesGroups.push(getTopText(self, d['nodes'], d['topicKey']))
        })
        getEntitiesPositions(self)
        self.drawEntities()
      }
    },

    changeHexagonMode: function () {
      let self = this

      let mode = self.hexagon_mode

      console.log(mode)

      let path = this.map_svg.selectAll('g.hexagon_glyph_g')
        .selectAll('path')
        .data(d => {
          return self.getPaths(d.node, self.r_scale, mode)
        })

      path.exit().remove()

      path.enter()
        .append('path').attr('d', d => {
          return d3.arc()
            .innerRadius(d[0] / 2)
            .outerRadius(d[0])
            .startAngle(d[1])
            .endAngle(d[2])
            .cornerRadius(0)()
        })
        .attr('class', d => {
          return 'coverage' + ' coverage' + d[4]
        })
        .style('fill', (d, i) => {
          return Global.topicColorScale(d[3])
        })
        .style('stroke-width', 0)

      path.attr('d', d => {
        return d3.arc()
          .innerRadius(d[0] / 2)
          .outerRadius(d[0])
          .startAngle(d[1])
          .endAngle(d[2])
          .cornerRadius(0)()
      })
        .attr('class', d => {
          return 'coverage' + ' coverage' + d[4]
        })
        .style('fill', (d, i) => {
          return Global.topicColorScale(d[3])
        })
    },

    updateHexagon: function () {

      let self = this

      let hexagon_g_selection = self.map_svg.selectAll('g.hexagon_g')


      self.border_g.selectAll('*').remove()
      self.axis_g.selectAll('*').remove()
      hexagon_g_selection
        .transition()
        .duration(800)
        .attr('transform', d => {
          let x = d.hexagon.cx * Global.dx
          let y = self.canvas_size - d.hexagon.cy * Global.dy
          return 'translate(' + x + ',' + y + ')'
        })



    },

    drawEntities: function () {
      let self = this

      // return
      let svg = self.entity_g

      svg.selectAll('*').remove()

      svg.selectAll('g')
        .data(Global.entitiesGroups)
        .enter()
        .append('g')
        .attr('class', d => {
          return 'entities_g ' + 'entities_g_topic' + d.topic
        })
        .selectAll('text')
        .data(d => d['top_entities'])
        .enter()
        .append('text')
        .text(d => {
          return d.word
          // return d[0].split(' ').pop()
        })
        .style("fill", d => {
          return '#eee'
        })
        .attr('filter', "url(#whiteOutlineEffect)")
        .attr('x', d => d.x)
        .attr('y', d => self.canvas_size - d.y)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'middle')
        .style('font-size', d => d.size)
        .style('font-weight', 'bold')

    },

    drawBorders: function (borders) {
      let self = this
      let dx = Global.dx
      let dy = Global.dy
      let radius = self.radius
      for (let i = 0; i < borders.length; i++) {
        for (let j = 0; j < borders[i].length; j++) {
          let border = borders[i][j]
          border['path'].forEach(p => {
            p.x = p['coordinate']['x'] * dx + p['coordinate']['r_x'] * self.radius
            p.y = self.canvas_size - (p['coordinate']['y'] * dy + p['coordinate']['r_y'] * self.radius)
          })
        }
      }

      // console.log(borders)
      self.border_g.selectAll('*').remove()

      let svg = this.border_g

      svg.selectAll('g')
        .data(borders)
        .enter()
        .append('g')
        .selectAll('path')
        .data(d => d)
        .enter()
        .append('path')
        .attr('d', d => {
          return 'M' + d['path'].map(d => [d.x, d.y]).join("L")
        })
        .attr('class', d => {
          return 'border ' + 'border_' + d.region_id
        })
        .style('fill', 'none')
        .style('stroke-width', 1)
        .style('stroke', '#b8b8b8')


    },

    drawPaths: function () {
      // return
      let self = this
      let svg = this.path_g

      if (Global.selectedEntities.length > 0 && Global.selectedEntities[0].split('_')[0] == 'hunter biden') {
        return
      }

      svg.selectAll('*').remove()
      // var t = d3.transition()
      //   .duration(1000)
      //   .ease(d3.easeLinear);
      // console.log(this.paths_points)
      this.paths_points = this.paths_points.slice(0, 1)

      let weightScale = d3.scaleSqrt().domain([1, 100]).range([2, 6]).clamp(true)

      this.paths_points.sort((a, b) => {
        return b.weight - a.weight
      })



      svg.selectAll("*").remove()

      svg.selectAll('g')
        .data(this.paths_points)
        .enter()
        .append('g')
        .append('path')
        .attr('class', 'route_path')
        .style('stroke', '#b8b8b8')
        .style('stroke-width', d => {
          return weightScale(d.weight)
        })
        // .attr("marker-end", "url(#arrowhead)")
        .style('stroke-dasharray', '8 4')
        // .style('fill', 'none')
        // .transition()
        // .duration(4000)
        // .ease(d3.easeCubicInOut)
        .attr('d', d => {
          return 'M' + d.points.join("L")
        })




    },

    changeMapLayout: function () {
      let self = this
      // console.log(self.map_mode)
      // 
      Global.nodesGroups = []

      let articles = Global.articleIds
      let tag = 'all'
      if (Global.filteredArticles != null) {
        articles = Global.filteredArticles.map(d => d[0])
        tag = 'part'
      }

      if (self.map_mode == 'sim.') {
        calTopicsNodesPosition(this, articles, this.mapLayoutCallBack, 'change layout')
      } else {
        self.drawFunctions(this.nodes, tag)
      }
    },

    mapLayoutCallBack: function (hexagons, tag) {

      let self = this

      function callback() {
        self.drawPaths()
        self.drawBorders(Global.borders)
        self.drawEntities()
        self.drawCoastLine()
        self.drawCoastLinePerson()
        // self.drawSideHexagons()

      }

      this.entity_g.selectAll('*').remove()

      if (tag == 'change layout') {
        this.updateHexagon()
        setTimeout(callback, 1300)
      } else {
        this.drawHexagons(hexagons)
        callback()
      }




      // setTimeout(this.drawBorders(Global.borders), 2200)
      // setTimeout(this.drawEntities, 2200)

    },

    judgeInteraction: function (node) {
      let tag = false

      if (Global.clickedHexagon) {
        return false

      }
      if (node.articles.length == 0) {
        return false
      }

      if (Global.selectedTopic != null) {
        if (node.keyTopic == Global.selectedTopic) {
          tag = true
        }
      } else {
        tag = true
      }



      return tag
    },

    drawCoastLinePerson: function () {

      let self = this

      let coast_color = '#666666'

      let svg = self.coastline_person_g

      svg.selectAll('*').remove()

      let dx = Global.dx
      let dy = Global.dy
      let radius = self.radius

      let max_fre = 0

      for (let topicKey in Global.topicNodeBorderInfo) {
        let persons = Global.topicNodeBorderInfo[topicKey]['coastLinePersons']
        max_fre = Math.max(max_fre, d3.max(persons, d => d[1]))
      }

      // console.log('max_fre', max_fre)


      let portSizeScale = d3.scaleSqrt().domain([1, 300]).range([2, self.radius / 2 - 2]).clamp(true)

      for (let topicKey in Global.topicNodeBorderInfo) {

        let persons = Global.topicNodeBorderInfo[topicKey]['coastLinePersons']

        if (persons.length == 0) {
          continue
        }

        // console.log('?????', persons)

        let g = svg.append('g').attr('class', 'topic ' + 'topic_' + topicKey)
          .selectAll('g')
          .data(persons)
          .enter()
          .append('g')


        let lg = g.append('g')
        let pg = g.append('g')


        pg.attr('transform', d => {
          let x = d.hexagon.cx * Global.dx
          let y = self.canvas_size - d.hexagon.cy * Global.dy
          d.x = x
          d.y = y
          return `translate(${x}, ${y})`
        })

        let port = "M10,2 L10,8 A3,3 0 0 1 7,11 L7,10 A2,2 0 0 0 9,8 L9,2"


        pg.append('circle')
          .attr('r', d => {
            d.r = portSizeScale(d[1])
            return d.r
          })
          .style('fill', coast_color)
        // pg.append('path')
        //   .attr('d', d => {
        //     // return port
        //     return invertedTrianglePath(10)
        //   })
        //   .style('stroke', 'gray')
        //   .style('stroke-width', 1)
        //   .style('fill', 'gray')

        pg.append('text').text(d => {
          let words = d[0].split(' ')
          let name = ''
          if (words.length > 1) {
            for (let i = 0; i < words.length - 1; i++) {
              name = name + words[i][0] + '. '
            }
            name = name + words[words.length - 1]
          } else {
            name = words[0]
          }
          return name
        })
          .style("fill", d => {
            return coast_color
          })
          .attr('dx', d => {
            if (d.hexagon_direction == 'right') return d.r + 2
            if (d.hexagon_direction == 'left') return -1 * d.r - 2
            return 0
          })
          .attr('dy', d => {
            if (d.hexagon_direction == 'up') return -1 * d.r - 2
            if (d.hexagon_direction == 'bottom') return d.r + 2
            return 0
          })
          .attr('text-anchor', d => {
            if (d.hexagon_direction == 'right') return 'start'
            if (d.hexagon_direction == 'left') return 'end'

            return 'middle'
          })
          .attr('alignment-baseline', d => {
            if (d.hexagon_direction == 'up') return 'bottom'
            if (d.hexagon_direction == 'bottom') return 'hanging'
            return 'middle'
          })
          .attr('font-size', d => {
            return portSizeScale(d[1]) + 10
          })
          .attr("font-weight", 'bold')
          .style('opacity', 1)


        var lineGenerator = d3.line()
          .x(function (d) { return d[0] })
          .y(function (d) { return d[1] })
          .curve(d3.curveBasis)

        lg.selectAll('path')
          .data(d => {
            let links = d.related_hexagons.map(h => {
              let rp = Global.polygons_array[h[0]]
              return [
                [d.x, d.y],
                [rp.cx * Global.dx, self.canvas_size - rp.cy * Global.dy],
                h[1]
              ]
            })
            // return links.filter(d => d[2] > 2)
            return links
          })
          .enter()
          .append('path')
          .attr('d', d => {
            let x1 = d[0][0],
              y1 = d[0][1],
              x2 = d[1][0],
              y2 = d[1][1]

            let dr = Math.sqrt((x1 - x2) * (x1 - x2) + (y1 - y2) * (y1 - y2))
            let str = "M" + x1 + ',' + y1 + 'A' + dr + ',' + dr + ' 0 0, 0 ' + x2 + ',' + y2
            return str
            // return lineGenerator([d[0], d[1]])
          })
          .style('fill', 'none')
          .style('stroke-width', d => {
            return 1
            // return Math.sqrt(d[2])
          })
          .style('stroke', coast_color)


      }

      function invertedTrianglePath(size) {
        const height = (size * Math.sqrt(3)) / 2
        return `M 0,${height / 2} L ${size / 2},${-height / 2} L ${-size / 2},${-height / 2} Z`
      }

    },

    drawCoastLine: function () {

      let self = this

      let svg = self.coastline_g

      let dx = Global.dx
      let dy = Global.dy
      let radius = self.radius
      let topicKeyArticle = {}

      svg.selectAll('*').remove()


      self.topicsNodesArray.forEach(d => {
        topicKeyArticle[d.topicKey] = [0, 0]
        d.nodes.forEach(n => {
          n.articles.forEach(a => {
            let source = Global.articleDetails[a][Global.sourceIndex]
            if (source == Global.source1name) {
              topicKeyArticle[d.topicKey][0] += 1
            } else {
              topicKeyArticle[d.topicKey][1] += 1
            }
          })
        })
      })

      console.log('topicKeyArticle', topicKeyArticle)

      for (let topicKey in Global.topicNodeBorderInfo) {

        let border = Global.topicNodeBorderInfo[topicKey]['coastLine']['path']
        let topicKey = Global.topicNodeBorderInfo[topicKey]['coastLine']['topicKey']

        let strip = 'url(#cu_stripe1)'

        if (topicKeyArticle[topicKey][0] < topicKeyArticle[topicKey][1]) {
          strip = 'url(#cu_stripe2)'
        }

        border['path'].forEach(p => {
          p.x = p['coordinate']['x'] * dx + p['coordinate']['r_x'] * self.radius
          p.y = self.canvas_size - (p['coordinate']['y'] * dy + p['coordinate']['r_y'] * self.radius)
        })

        svg.append('path')
          .datum(border)
          .attr('d', d => {
            return 'M' + d['path'].map(d => [d.x, d.y]).join("L")
          })
          .attr('class', d => {
            return 'coastline ' + 'coastline_' + d.region_id + 'topic ' + 'topic_' + d.region_id
          })
          .style('fill', 'none')
          // .style('fill', strip)
          .style('stroke-width', 0.5)
          .style('stroke', Global.source1Color)
          .style('stroke-dasharray', '8, 4')
          .style('stroke-width', 1)
          .style('stroke', d => {
            return Global.topicColorScale(d.region_id)
          })
        // .style('opacity', 0.2)


      }

    },


    drawSideHexagons: function () {
      let self = this


      let g = self.svg.append('g')

      for (let topicKey in Global.topicNodeBorderInfo) {

        let hs = Global.topicNodeBorderInfo[topicKey]['sideHexagons']

        // console.log('hs', hs)

        let hexagon_g = g.append('g').selectAll('g')
          .data(hs)
          .enter()
          .append('g')
          .attr('transform', d => {
            let h = Global.polygons_array[d]
            let x = h.cx * Global.dx
            let y = self.canvas_size - h.cy * Global.dy
            // console.log(x, y)
            return 'translate(' + x + ',' + y + ')'
          })

        hexagon_g.append('path')
          .attr('d', d => {
            let points = Global.hexagonGrids.map(p => {
              return [p[0] * self.radius, p[1] * self.radius]
            })
            return 'M' + points.join('L') + 'Z'
          })
          .style('fill', 'red')
          .style('opacity', 0.1)


        hexagon_g.append('text')
          .text(d => {
            let h = Global.polygons_array[d]
            let t = Global.hexagonDis[d]
            // return Global.hexagonDis[d] + ',' + h.cx + ':' + h.cy
            return h.cx + ':' + h.cy + ',' + t.cx + ':' + t.cy
          })
          .style('font-size', '0.5rem')

        // .style('opacity', 0.2)


      }
    },

    refresh: function () {
      let self = this
      console.log('refresh view')

      Global.filteredArticles = null
      self.map_mode = 'axis'
      self.dealWithNewArticles()

      self.$store.state.refreshView = Math.random()
    },



    getLeafNodes: function (tree) {
      let self = this
      let leafNodes = []

      goTree(tree)

      function goTree(tree) {
        if (tree['children'] == undefined) {
          let node = JSON.parse(JSON.stringify(tree))
          node.all_articles = node.articles
          node.all_source1_num = node.source1_num
          node.all_source2_num = node.source2_num
          leafNodes.push(node)
        } else {
          for (let child of tree['children']) {
            goTree(child)
          }
        }
      }

      let max_source1_num = d3.max(leafNodes, d => {
        return d.source1_num
      })
      let max_source2_num = d3.max(leafNodes, d => {
        return d.source2_num
      })




      let r_scale = d3.scaleSqrt().domain([0, 1, Math.max(max_source1_num, max_source2_num)])
        .range([0, 2, self.radius * Math.sqrt(3) / 2])
        .clamp(true)

      self.r_scale = r_scale
      return leafNodes
    },

    changeRadius: function () {
      // this.drawHexagonMap()
      this.genHexagons()
      this.dealWithNewArticles()
    }

  }

}

</script>
<style>
#overview {
  position: absolute;
  width: 100%;
  height: 100%;
}

#overview_left {
  position: absolute;
  top: 0;
  left: 0;
  width: 20%;
  height: 100%;
  /*border: 1px solid #eee;*/
  /*background-color: '#ccc'*/
}

#overview_main {
  position: absolute;
  top: 25px;
  left: 0%;
  border-left: 1px solid #eee;
  width: 100%;
  height: calc(100% - 25px);
  /*background-color: '#ccc'*/
}


#selection_info {
  position: absolute;
  top: 35px;
  right: 10px;
  border: 2px solid #eee;
  padding: 5px 5px 5px 5px;
  border-radius: 3px;
  /*font-weight: bold;*/
  width: 36%;
  font-family: Roboto;
}

/*.route_path {
  stroke-dasharray: 100;
  stroke-dashoffset: 100;
  animation: dash 5s linear alternate infinite;
}
*/
@keyframes dash {
  to {
    stroke-dashoffset: 0;
  }
}

.selection_info_panel {
  margin-top: 5px;
}

.t-axis text {
  font-size: 0.7rem;
  font-family: Roboto !important;
}

.t-axis path {
  stroke-width: 1;
  stroke: #ccc;
  color: #ccc;

}

.t-axis line {
  stroke: #ccc;
  stroke-width: 1;
  color: #ccc;
}




.my-switch .el-switch__core:after {
  height: 12px;
  /* 修改为你想要的高度 */
  width: 12px;
}



.my-switch .el-switch__core {
  height: 16px;
  /* 修改为你想要的高度 */
}

.el-switch__label * {
  font-size: 12px;
}

.el-slider__bar {
  background-color: #888;
  /*height: 4px;*/
}

.el-slider__runway {
  /*height: 4px;*/
}

.el-slider__button {
  border: 1px solid #888;
  width: 12px;
  height: 12px;
}
</style>
