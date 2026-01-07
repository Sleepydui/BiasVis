<template>
  <div id="overview">
    <div class="view_header">
      Map View
      <div style="display: inline-block; margin-left: 50px;">
        <span style="font-weight: bold; cursor: pointer;" @click="refresh">
          <i class="el-icon-refresh-right"></i>
        </span>
      </div>
    </div>
    <div style="position: absolute; top: -500px">
      <svg>
        <defs>
          <filter id="whiteOutlineEffect">
            <feMorphology in="SourceAlpha" result="DILATED" operator="dilate" radius="0.8"></feMorphology>
            <feFlood flood-color="#222222" flood-opacity="1" result="PINK"></feFlood>
            <feComposite in="PINK" in2="DILATED" operator="in" result="OUTLINE"></feComposite>
            <feMerge>
              <feMergeNode in="OUTLINE" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
            <!--     <feMorphology in="SourceAlpha" result="DILATED" operator="dilate" radius="1" />
          <feColorMatrix in="DILATED" result="GREYED" type="matrix" values="-1 0 0 1 0, 0 -1 0 1 0, 0 0 -1 1 0, 0 0 0 1 0" />
          <feMerge>
            <feMergeNode in="GREYED" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
 -->
          </filter>
        </defs>
        <defs>
          <filter id="dropshadow" x="-40%" y="-40%" width="180%" height="180%" filterUnits="userSpaceOnUse">
            <feGaussianBlur in="SourceAlpha" stdDeviation="3" /> <!-- stdDeviation is how much to blur -->
            <feOffset dx="5" dy="5" result="offsetblur" />
            <feOffset dx="-5" dy="-5" result="offsetblur" />
            <feMerge>
              <feMergeNode />
              <feMergeNode in="SourceGraphic" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        <filter id='areashadow' color-interpolation-filters="sRGB">
          <feDropShadow dx="0" dy="0" stdDeviation="3" flood-opacity="0.8" />
        </filter>
      </svg>
    </div>
    <!--     <div id="overview_left">
    </div> -->
    <div id='overview_main'>
    </div>
    <div id='selection_info' style="text-align: left;">
      <div id='entity_selection_info' class='selection_info_panel' style="font-size: 0.9rem;">
        <span v-for="entity in selectedEntities" style="border: 0px solid #ccc; padding-left: 3px; margin-left: 5px;border-radius: 2px">
          {{ entity.split('_')[0] }}
        </span>
      </div>
      <div id='time_selection_info' class='selection_info_panel' style="font-size: 0.8rem;">
        <span v-for="info in timeInfo" style="margin-left: 5px;">
          {{ info }}
        </span>
      </div>
      <div id='new_media_info' class='selection_info_panel' style="font-size: 0.8rem;">
        <span v-for="info in mediaInfo" style="margin-left: 5px;">
          {{ info }}
        </span>
      </div>
    </div>
    <!--    <div id='control'>
      <el-row>
        <el-col :span="4">
          <div class="icon_s" id="zoom_out">
            <i class="el-icon-minus"></i>
          </div>
        </el-col>
        <el-col :span="16">
          <div>
            <el-slider v-model="zoom_value" :step="1" :max="max_zoom" :min="min_zoom" show-stops>
            </el-slider>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="icon_s" id='zoom_in'>
            <i class="el-icon-plus"></i>
          </div>
        </el-col>
      </el-row>
    </div> -->
    <!-- <div id='path_control' class="block">
      <el-row>
        <el-col :span="6">
          <div class="icon_s">
            <span>Path</span>
          </div>
        </el-col>
        <el-col :span="18">
          <el-slider v-model="threshold" :min="path_min" :max="path_max" :change="filterPath()"></el-slider>
        </el-col>
      </el-row>
    </div> -->
  </div>
</template>
<script>
import { mapGetters } from 'vuex';


// import { generateHexagon } from './js/generate_hexagon.js'
import { generateHexagon } from './bubble/generate_hexagon.js'

import { forceLayout } from './bubble/force_layout.js'

// import { placeSubevents } from './js/place_subevents.js'


// import { getEventNodes } from './js/get_event_nodes.js'

import { bubbletreemap } from './bubble/bubblelayout.js'

import { placeNodes, rotateLayout } from './bubble/place_node.js'

import { Word } from './word/place_word.js'

import { extractPath } from './bubble/extract_path.js'

import { Navigation } from './navigation/navigation.js'

import { Border } from './border/border.js'

import { Trajectory } from './trajectory/trajectory.js'

import { Keynode } from './keynode/keynode.js'

import { adjustWordWeight } from './word/word_tfidf.js'

export default {
  name: 'Overview',
  data() {
    return {
      news_array: 0,
      div_id: "#overview_main",
      color1: '#29abe2',
      color2: '#cfb2d3',
      radius: 5,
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
      path_max: 10
      // area_border_color: 'green'
      // province_border_color: '#999',
      // country_border_color: '#999'
    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida', 'selectEntity', 'adjustRegionColor', 'adjustKeywords', 'changeMapLevel', 'filterArticles', 'refreshView']),
  },

  mounted: function() {
    // this.drawHexagonMap()

    if (Global.hTree != undefined) {
      seedrandom('hello.', { global: true })
      // this.drawHexagonMap()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      // this.drawOverview()'
      this.drawHexagonMap()

    },
    adjustRegionColor: function() {
      let self = this
      Border['adjustRegionColor'](self)
    },

    adjustKeywords: function() {
      let self = this
      // body...
      Word['adjustKeywords'](self)
    },
    changeMapLevel: function() {
      let self = this

      Navigation.adjustShownLevels(self)
    },
    filterArticles: function() {
      let self = this

      if (Global.mouseAreaStatus == 'over') {
        return
      }

      if (Global.selectedEntities.length > 0) {
        self.selectedEntities = Global.selectedEntities
      } else {
        self.selectedEntities = []
      }

      if (Global.brushedTimeRange != null) {
        self.timeInfo = [Global.timeInfoText]
      } else {
        self.timeInfo = []
      }

      if (Global.filteredArticles != null) {
        self.mediaInfo = [
          Global.source1 + ': ' + Global.fitleredSource1Num,
          Global.source2 + ': ' + Global.fitleredSource2Num
        ]
      } else {
        self.mediaInfo = []
      }




      console.time('update words')


      Word['updateWords'](self)

      // 可以右击控制关键词的显示、消失

      // if (Global.mouseAreaStatus == 'over') {
      //   self.svg.selectAll('.hexagon_word_layer').attr('visibility', 'hidden')
      //   self.svg.selectAll('.hexagon_word_layer_update').attr('visibility', 'hidden')
      // } else {
      //   if (Global.filteredArticles != null) {
      //     self.svg.selectAll('.hexagon_word_layer_update').attr('visibility', 'visible')

      //   } else {
      //     self.svg.selectAll('.hexagon_word_layer').attr('visibility', 'visible')
      //   }
      // }


      console.timeEnd('update words')

      console.time('update map')

      Keynode['updateHexagons'](self)
      console.timeEnd('update map')


      Border['updateArea'](self)

      // self.filterPath()
    },

    refreshView: function() {
      let self = this
      self.selectedEntities = []
      self.timeInfo = []
      self.mediaInfo = []
      Global.filteredArticles = null

      Word['updateWords'](self)
      console.timeEnd('update words')

      console.time('update map')

      Keynode['updateHexagons'](self)
      console.timeEnd('update map')


      Border['updateArea'](self)


    }
  },
  methods: {


    filterPath: function() {
      let self = this
      console.log(self.threshold)
      if (Global.selectedEntity != null) {
        Trajectory['drawEntityPath'](self, Global.selectedEntity, self.threshold)
      }
    },
    refresh: function() {
      let self = this
      console.log('refresh view')
      self.$store.state.refreshView = Math.random()
    },
    drawHexagonMap: function() {
      // return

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


      this.view_width = view_width
      this.view_height = view_height

      this.virtual_canvas_width = 1000

      this.virtual_canvas_height = 1000


      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('class', 'canvas')
        .attr('transform', 'translate(' + (padding.left) + ',' + (padding.top + 10) + ')')

      this.svg = svg

      this.svg.append('marker').attr('id', 'arrow')
        .attr('markerHeight', 5)
        .attr('markerWidth', 5)
        .attr('markerUnits', 'strokeWidth')
        .attr('orient', 'auto')
        .attr('refX', 5)
        .attr('refY', 5)
        .attr('viewBox', '0 0 10 10')
        .append('svg:path')
        .attr('d', "M 0 0 L 10 5 L 0 10 z")
        .attr('fill', '#bbb')


      this.svg.append('marker').attr('id', 'route_arrow')
        .attr('markerHeight', 5)
        .attr('markerWidth', 5)
        .attr('markerUnits', 'strokeWidth')
        .attr('orient', 'auto')
        .attr('refX', 5)
        .attr('refY', 5)
        .attr('viewBox', '0 0 10 10')
        .append('svg:path')
        .attr('d', "M 0 0 L 10 5 L 0 10 z")
        .attr('fill', '#bbb')

      this.route_svg = this.svg.append('g').attr('id', 'route_svg')
      this.country_svg = this.svg.append('g').attr('id', 'contry_svg')



      Global.svg = svg

      let x_num = Math.floor(this.virtual_canvas_width / (self.radius * Math.sin(Math.PI / 3) * 2)),
        y_num = Math.floor(this.virtual_canvas_width / (self.radius * 1.5))

      // let x_num = 50
      // let y_num = 50

      generateHexagon(svg, x_num, y_num, self.radius)

      let big_diff = Global.max_bias_num

      // this.drawLegend()

      this.calCountriesLayout()



    },

    calCountriesLayout() {

      // 每个国家在相同的六边形地图绘制
      // 然后放在同一个地图上，布局，进行相应偏移
      let self = this
      let country_nodes_array = []
      let countries = []

      Global.islandNodes = []

      Global.id2hexagonNodes = {}

      const fillColour = d3.scaleOrdinal(d3.schemeCategory10)

      for (let i = 0; i < Global.hTree['children'].length; i++) {
        let country_nodes = this.calCountryLayout(Global.hTree['children'][i])
        country_nodes_array.push(country_nodes)
        let box = self.getBoundingBoxRadius(country_nodes)
        countries.push({
          'radius': Math.max(box[0][1] - box[0][0], box[1][1] - box[1][0]) / 2,
          'id': Global.hTree['children'][i]['id'],
          'vector': Global.hTree['children'][i]['vector'],
          'center': [(box[0][0] + box[0][1]) / 2, (box[1][0] + box[1][1]) / 2]
        })
      }

      // Global.ratio = 1.2

      // Global.dx = Global.dx * Global.ratio
      // Global.dy = Global.dy * Global.ratio

      function callback() {

        let min_x = 100000000,
          max_x = 0,
          min_y = 100000000,
          max_y = 0

        let country_nodes_info = []
        for (let i = 0; i < country_nodes_array.length; i++) {

          // if (i > 0) {
          //   break
          // }
          let country_nodes = country_nodes_array[i]

          let country = countries[i]

          let dx = country.x - country.center[0],
            dy = country.y - country.center[1]


          country_nodes_info.push({ 'dx': dx, 'dy': dy, 'country_nodes': country_nodes, 'index': i, 'ave_date': Global.hTree['children'][i]['ave_date'] })

          country_nodes.forEach(d => {

            Global.id2hexagonNodes[d.data.id] = d

            let polygon = Global.polygons_array[d.polygon_index]
            let x = polygon.cx * Global.dx + dx
            let y = polygon.cy * Global.dy + dy

            min_x = Math.min(x, min_x)
            min_y = Math.min(y, min_y)
            max_x = Math.max(x, max_x)
            max_y = Math.max(y, max_y)
          })
        }

        let c_width = max_x - min_x + 2 * self.radius + 10
        let c_height = max_y - min_y + 2 * self.radius + 10


        self.ratio = Math.min(self.view_width / c_width, self.view_height / c_height)

        Global.dx = self.ratio * Global.dx
        Global.dy = self.ratio * Global.dy
        self.radius = self.ratio * self.radius

        Global.radius = self.radius

        Global.articleNumScale = d3.scaleSqrt().domain([1, Global.max_article_num / 2, Global.max_article_num])
          .range([2, self.radius * 0.3, self.radius * 0.4])
          .clamp(true)


        // Global.articleNumScale = d3.scaleSqrt().domain([1, Global.max_article_num / 2, Global.max_article_num])
        //   .range([2, self.radius * 0.6, self.radius * 0.9])
        //   .clamp(true)


        // 每个country中的node，包含一个词组，依据频率排序，太多相似的高频词，
        // 现在依据tf-idf, 调整一下，词频的权重
        // 
        // adjustWordWeight(self, country_nodes_info)


        country_nodes_info.forEach(d => {
          d.dx = d.dx * self.ratio - (self.ratio * (max_x + min_x) / 2 - self.view_width / 2)
          d.dy = d.dy * self.ratio - (self.ratio * (max_y + min_y) / 2 - self.view_height / 2)
          // d.dx = d.dx * self.ratio
          // d.dy = d.dy * self.ratio
          Global.islandNodes.push(d.country_nodes)
          // self.drawBorders(d.country_nodes, d.dx, d.dy)


          Border.drawBorders(self, Global.hTree['children'][d.index], d.country_nodes, d.dx, d.dy)
          self.drawHexagons(d.country_nodes, d.dx, d.dy)
        })


        // self.drawPathBetweenCountries(self.svg, country_nodes_info)


        // Navigation.addNavigation(self)
        // Navigation.adjustShownLevels(self)

        self.$store.state.finishMapLoading = Math.random()

        // Navigation.addNavigation(self)
        // Navigation.adjustShownLevels(self)

        // Keynode.showKeynodes(self)
      }

      forceLayout(self.svg, self.view_width, self.view_height, countries, callback)

    },

    getBoundingBoxRadius: function(nodes) {
      let self = this
      let x_range = d3.extent(nodes, d => d.x)
      let y_range = d3.extent(nodes, d => d.y)

      x_range[0] = x_range[0] - self.radius
      x_range[1] = x_range[1] + self.radius

      y_range[0] = y_range[0] - self.radius
      y_range[1] = y_range[1] + self.radius

      // return Math.max(x_range[1] - x_range[0], y_range[1] - y_range[0]) / 2
      return [x_range, y_range]
    },

    adjustCountryLayout() {

    },

    calCountryLayout(countryHierarchy) {

      let self = this

      let svg = this.svg

      // let countryHierarchy = Global.countryHierarchies[index]


      let root = d3.hierarchy(countryHierarchy)
        .sum(function(d) { return self.radius; }) // sum 后的值，设为value
      // .sort(function(a, b) { return b.name - a.name; }) // 要有sort函数不然布局不稳定

      // 原有的属性会归为data
      // data: {name: 'llll', uncertainty: 5, children: Array(3)}
      // depth: 0
      // height: 1
      // parent: null
      // value: 33




      let bubbleLayout = bubbletreemap().hierarchyRoot(root)
        .width(self.virtual_canvas_width)
        .height(self.virtual_canvas_height)
        .padding(0)
        .curvature(0)
        .colormap(["#8dd3c7", "#ffffb3", "#bebada", "#fb8072", "#80b1d3", "#fdb462", "#b3de69", "#fccde5", "#d9d9d9", "#bc80bd", "#ccebc5", "#ffed6f"])



      let hierarchyRoot = bubbleLayout.doLayout().doColoring().hierarchyRoot()

      let leafNodes = hierarchyRoot.descendants().filter(function(candidate) {
        // if (candidate.children != undefined) {
        //   return !candidate.children[0].children
        // }
        return !candidate.children;
      })


      // if (index > 0) {
      //   leafNodes.forEach(d => {
      //     d.x = d.x + view_width / 3
      //   })
      // } else {
      //   leafNodes.forEach(d => {
      //     d.x = d.x - view_width / 10
      //   })
      // }

      placeNodes(leafNodes, countryHierarchy)

      return leafNodes


    },

    drawHexagons: function(nodes, dx, dy) {
      let self = this


      // let parent = Global.articlesClusters['parent']
      // 
      // console.log('nodes', nodes)

      const fillColour = d3.scaleOrdinal(d3.schemeCategory10)
      // big_diff = 10

      let R = self.radius * 0.5

      let sqrt3 = Math.sin(Math.PI / 3) // 

      let edge_center = [
        [0.5, -1 * sqrt3, 30], // 顺时针的角度
        [sqrt3, 0, 90],
        [0.5, sqrt3, 150],
        [-0.5, sqrt3, 210],
        [-1 * sqrt3, 0, 270],
        [-0.5, -1 * sqrt3, 330]
      ]

      nodes.forEach(d => {
        let polygon = Global.polygons_array[d.polygon_index]
        d.cx = polygon.cx * Global.dx + dx
        d.cy = polygon.cy * Global.dy + dy
      })

      // nodes.forEach(d => {
      //   d.data['ancestors_colors'] = d.data.ancestors.map(id => {
      //     return Global.id2treeNode[id].coverage_color
      //   })

      //   let angle = Global.calVectorAngle(d.data.cnn_vector, d.data.foxnews_vector)
      //   d.data.bias_color = Global.biasColorScale(angle)
      // })

      // nodes.forEach(d => {
      //   d['words_edges'] = [0, 0, 0, 0, 0, 0] // 六边形的六个边之处，是否可以放上文字
      //   // 1 表示和邻居的六边形是兄弟
      //   // 2 表示邻居六边形在下一级，且当前节点的父亲是该邻居节点的祖先
      //   // 否则的话，可用的空间就是，该节点父节点的收缩空间
      // })


      // Border.setBoderWordLayoutArea(nodes)

      let select_heaxgon_tag = false
      let svg = this.country_svg
      let hexagon_g = svg.append('g').attr('id', 'hexagon_g')
        .selectAll('g')
        .data(nodes)
        .enter()
        .append('g')
        .attr('transform', d => {
          // return 'translate(' + d.x + ',' + d.y + ')'
          // return d.x
          // let polygon = Global.polygons_array[d.polygon_index]
          // return 'translate(' + (polygon.cx * Global.dx + dx) + ',' + (polygon.cy * Global.dy + dy) + ')'
          return 'translate(' + d.cx + ',' + d.cy + ')'
        })
        .attr('class', 'hexagon_g')
        .attr('id', d => {
          return 'hexagon_g_' + d.data.id
        })
        // .attr('visibility', 'hidden')
        .on('click', d => {
          svg.select('#background_hexagon_' + d.data.id).style('filter', 'url(#dropshadow)')

          Global.selectedHexagonArticles = d.articles
          select_heaxgon_tag = true
          self.$store.state.selectHexagon = Math.random()
        })
        .on('mouseover', d => {
          if (!select_heaxgon_tag) {
            svg.selectAll('.background_hexagon').style('filter', '')
            svg.select('#background_hexagon_' + d.data.id).style('filter', 'url(#dropshadow)')
          }
        })
        .on('mouseout', d => {
          if (!select_heaxgon_tag) {
            svg.select('#background_hexagon_' + d.data.id).style('filter', '')
          }
          select_heaxgon_tag = false
        })



      // hexagon_g.append('circle')
      //   .attr('r', 1)
      //   .style('fill', 'red')


      // return 
      // 底图
      // 
      // 

      hexagon_g.append('path')
        .attr('d', d => {
          // let p = Global.hexagonGrids
          // let r = self.articleNumScale(d.data.article_num) * 2

          d.articles = d.data.articles

          let points = Global.hexagonGrids.map(p => {
            return [p[0] * R, p[1] * R]
          })
          return 'M' + points.join('L') + 'Z'
        })
        .attr('class', 'hexagon_bias background_hexagon')
        .style('fill', (d, i) => {
          d.all_vector_similarity = d.data.vector_similarity
          // let angle = Global.calVectorAngle(d.data.cnn_vector, d.data.foxnews_vector)
          // 白色背景就是只有单个媒体存在
          return Global.contentSimilarityColorScale(d.data.vector_similarity)
        })
        .style('stroke', (d, i) => {
          return 'white'
          // return Global.contentSimilarityColorScale(d.data.vector_similarity)
        })
        .attr('id', d => {
          return 'background_hexagon_' + d.data.id
        })
        .style('stroke-width', 0)
        .style('opacity', 1)
      // .style('filter', 'url(#dropshadow)')
      // .on('click', d => {
      //   Global.selectedHexagonArticles = d.articles
      //   self.$store.state.selectHexagon = Math.random()
      // })
      // .append('title')
      // .text(d => {
      //   return d.data.id
      // })

      // stroke 改成和地图颜色一样？？现在有的区域stroke看清，有的看不清
      // 


      // return

      hexagon_g.append('path')
        .attr('d', d => {

          let r = Global.articleNumScale(d.data.article_num)

          // let r = self.radius


          d.articles = d.data.articles.map(id => {
            return Global.articleDetails[id]
          })
          // let r = self.radius

          let points = Global.hexagonGrids.map(p => {
            return [p[0] * r, p[1] * r]
          })
          return 'M' + points.join('L') + 'Z'
        })
        // .attr('visibility', 'hidden')
        .attr('class', 'hexagon_coverage')
        .style('fill', (d, i) => {
          // return 'black'
          // return fillColour(parent[parent[d.data.id]])
          return Global.divergingWordColor(d.data.source1_num / d.data.article_num)
        })
        .style('stroke-width', 0)
        .style('stroke', d => {
          return 'gray'
          // return Global.divergingColor(d.data.source1_num / d.data.article_num)
        })
      // .style('stroke', '#b3b3b3')
      // .style('opacity', 0.8)
      // .on('click', d => {
      //   Global.selectedHexagonArticles = d.articles
      //   self.$store.state.selectHexagon = Math.random()
      // })
      // .append('title')
      // .text(d => {
      //   return Global.source1 + ': ' + d.data.source1_num + ', ' + Global.source2 + ': ' + d.data.source2_num
      // })



      Word.addWords(self, nodes, true)
    },

    drawPathBetweenCountries: function(svg, country_nodes_info) {
      let g = this.route_svg

      // console.log(country_nodes_info)

      let time_order = d3.range(0, country_nodes_info.length)

      time_order.sort((a, b) => {
        return country_nodes_info[a].ave_date - country_nodes_info[b].ave_date
      })

      for (let i = 0; i < time_order.length - 1; i++) {
        let paths = getPathBetweenCountry(country_nodes_info[time_order[i]], country_nodes_info[time_order[i + 1]])



        g.append('path')
          .attr('d', paths[0])
          .style('fill', '#eee')
          .style('stroke', '#ccc')
          .style('stroke-width', 1)

        g.append('path')
          .attr('d', paths[1])
          .style('fill', 'none')
          .style('stroke', '#aaa')
          .style('stroke-width', 1.5)
          .attr("marker-end", d => {
            return "url(#route_arrow)"
          })
        // .attr("marker-mid", d => {
        //   return "url(#arrow)"
        // })

      }


      function getPathBetweenCountry(c_node1, c_node2) {
        let min_d = 10000000

        let _node1 = null,
          _node2 = null

        for (let i = 0; i < c_node1['country_nodes'].length; i++) {
          for (let j = 0; j < c_node2['country_nodes'].length; j++) {
            let node1 = c_node1['country_nodes'][i],
              node2 = c_node2['country_nodes'][j]

            let d = (node1.cx - node2.cx) * (node1.cx - node2.cx) + (node1.cy - node2.cy) * (node1.cy - node2.cy)

            if (d < min_d) {
              min_d = d
              _node1 = node1
              _node2 = node2
            }
          }
        }

        let mid = [(_node1.cx + _node2.cx) / 2, (_node1.cy + _node2.cy) / 2]

        let mid1_4 = [_node1.cx * 3 / 4 + _node2.cx / 4, _node1.cy * 3 / 4 + _node2.cy / 4]

        let mid3_4 = [_node1.cx * 1 / 4 + _node2.cx * 3 / 4, _node1.cy * 1 / 4 + _node2.cy * 3 / 4]

        let route_path = 'M' + [mid1_4, mid3_4].join('L')



        let route_area = []

        route_area.push([_node1.cx, _node1.cy - 5])
        route_area.push([_node2.cx, _node2.cy - 5])
        route_area.push([_node2.cx, _node2.cy + 5])
        route_area.push([_node1.cx, _node1.cy + 5])

        let route_area_path = 'M' + route_area.join('L') + 'Z'


        // let route_path = 'M' + _node1.cx + ',' + _node1.cy + 'L' + mid.cx + ',' + mid.cy + 'L' + _node2.cx + ',' + _node2.cy

        return [route_area_path, route_path]


      }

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
        .style('font-family', 'Roboto')
    },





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
  bottom: 30px;
  left: 30px;
}

.selection_info_panel {
  margin-top: 5px;
}

/*#control {
  position: absolute;
  bottom: 0;
  width: 40%;
  right: -10px;
}*/

/*#path_control {
  position: absolute;
  bottom: 0;
  width: 40%;
  left: 20px;
}
*/

/*#slider_in {
  position: absolute;
  bottom: 0;
  width: 80%;
}

.el-slider__bar {
  background-color: #666 !important;
}

.el-slider__button {
  border: 1px solid #666 !important;
  background-color: #666;
  width: 8px;
  height: 8px;
}

.icon_s {
  padding-top: 8px;
  cursor: pointer;
}*/

</style>
