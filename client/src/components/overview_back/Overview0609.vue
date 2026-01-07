<template>
  <div id="overview">
    <svg>
      <defs>
        <filter id="whiteOutlineEffect">
          <feMorphology in="SourceAlpha" result="MORPH" operator="dilate" radius="1" />
          <feColorMatrix in="MORPH" result="GREYED" type="matrix" values="-1 0 0 1 0, 0 -1 0 1 0, 0 0 -1 1 0, 0 0 0 1 0" />
          <feMerge>
            <!-- <feMergeNode in="WHITENED" /> -->
            <feMergeNode in="GREYED" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
    </svg>
    <div id="overview_left">
    </div>
    <div id='overview_main'>
    </div>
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

import { placeWords } from './bubble/wordle.js'

import { extractPath } from './bubble/extract_path.js'

import { Navigation } from './navigation/navigation.js'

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
      area_border_color2: '#ddd'
      // area_border_color: 'green'
      // province_border_color: '#999',
      // country_border_color: '#999'
    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida']),
  },

  mounted: function() {
    // this.drawHexagonMap()
    if (Global.hTree != undefined) {
      seedrandom('hello.', { global: true })
      this.drawHexagonMap()
      // this.drawLegend()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      // this.drawOverview()
      this.drawHexagonMap()
    }
  },
  methods: {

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


      this.view_width = view_width
      this.view_height = view_height

      this.virtual_canvas_width = 1000

      this.virtual_canvas_height = 1000


      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('class', 'canvas')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      this.svg = svg

      Global.svg = svg

      let x_num = Math.floor(this.virtual_canvas_width / (self.radius * Math.sin(Math.PI / 3) * 2)),
        y_num = Math.floor(this.virtual_canvas_width / (self.radius * 1.5))

      // let x_num = 50
      // let y_num = 50

      generateHexagon(svg, x_num, y_num, self.radius)

      let big_diff = Global.max_bias_num

      this.drawLegend()

      this.calCountriesLayout()

    },

    calCountriesLayout() {

      // 每个国家在相同的六边形地图绘制
      // 然后放在同一个地图上，布局，进行相应偏移
      let self = this
      let country_nodes_array = []
      let countries = []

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


          country_nodes_info.push({ 'dx': dx, 'dy': dy, 'country_nodes': country_nodes })

          country_nodes.forEach(d => {
            let polygon = Global.polygons_array[d.polygon_index]
            let x = polygon.cx * Global.dx + dx
            let y = polygon.cy * Global.dy + dy

            min_x = Math.min(x, min_x)
            min_y = Math.min(y, min_y)
            max_x = Math.max(x, max_x)
            max_y = Math.max(y, max_y)
          })

          // self.svg.append('g').selectAll('circle')
          //   .data(country_nodes)
          //   .enter()
          //   .append('circle')
          //   .attr('cx', d => { return d.x + dx })
          //   .attr('cy', d => { return d.y + dy })
          //   .attr('r', self.radius)
          //   .attr('class', 'hexagons')
          //   .style('fill', (d, i) => {
          //     return fillColour(d.data.depth)
          //   })
          //   .style('stroke', '#e6e6e6')
          //   .style('opacity', 1)

          // self.drawHexagons(country_nodes, dx, dy)
          // self.drawBorders(country_nodes, dx, dy)

          // let word_g = self.svg.append('g')
          //   .attr('class', 'word_g')
          //   .attr('transform', 'translate(' + dx + ',' + dy + ')')

          // placeWords(word_g, Global.countryHierarchies[i], self.view_width, self.view_height)


        }

        let c_width = max_x - min_x + 2 * self.radius + 20
        let c_height = max_y - min_y + 2 * self.radius + 20


        self.ratio = Math.min(self.view_width / c_width, self.view_height / c_height)

        Global.dx = self.ratio * Global.dx
        Global.dy = self.ratio * Global.dy
        self.radius = self.ratio * self.radius

        self.articleNumScale = d3.scaleSqrt().domain([0, 1, Global.max_article_num / 2, Global.max_article_num])
          .range([0, 2, self.radius * 0.7, self.radius * 0.8])
          .clamp(true)

        country_nodes_info.forEach(d => {
          d.dx = d.dx * self.ratio - (self.ratio * (max_x + min_x) / 2 - self.view_width / 2)
          d.dy = d.dy * self.ratio - (self.ratio * (max_y + min_y) / 2 - self.view_height / 2)
          // d.dx = d.dx * self.ratio
          // d.dy = d.dy * self.ratio

          self.drawHexagons(d.country_nodes, d.dx, d.dy)
          self.drawBorders(d.country_nodes, d.dx, d.dy)
        })


        Navigation.addNavigation(self)
        Navigation.adjustShownLevels(self)
      }

      forceLayout(self.svg, self.view_width, self.view_height, countries, callback)

    },

    getBoundingBoxRadius: function(nodes) {
      let x_range = d3.extent(nodes, d => d.x)
      let y_range = d3.extent(nodes, d => d.y)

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
      console.log('nodes', nodes)

      const fillColour = d3.scaleOrdinal(d3.schemeCategory10)
      // big_diff = 10


      nodes.forEach(d => {
        d.data['ancestors_colors'] = d.data.ancestors.map(id => {
          return Global.id2treeNode[id].coverage_color
        })

        let angle = Global.calVectorAngle(d.data.cnn_vector, d.data.foxnews_vector)
        d.data.bias_color = Global.biasColorScale(angle)
      })

      let svg = this.svg
      let hexagon_g = svg.append('g')
        .selectAll('g')
        .data(nodes)
        .enter()
        .append('g')
        .attr('transform', d => {
          // return 'translate(' + d.x + ',' + d.y + ')'
          // return d.x
          let polygon = Global.polygons_array[d.polygon_index]

          return 'translate(' + (polygon.cx * Global.dx + dx) + ',' + (polygon.cy * Global.dy + dy) + ')'
        })
        .attr('class', 'hexagon_g')
        .attr('id', d => {
          return d.data.id
        })


      // 底图

      hexagon_g.append('path')
        .attr('d', d => {
          // let p = Global.hexagonGrids
          // let r = self.articleNumScale(d.data.article_num) * 2

          let r = self.radius

          let points = Global.hexagonGrids.map(p => {
            return [p[0] * r, p[1] * r]
          })
          return 'M' + points.join('L') + 'Z'
        })
        .attr('class', 'hexagons')
        .style('fill', (d, i) => {

          let angle = Global.calVectorAngle(d.data.cnn_vector, d.data.foxnews_vector)

          return Global.biasColorScale(angle)
        })
        .style('stroke', (d, i) => {
          let angle = Global.calVectorAngle(d.data.cnn_vector, d.data.foxnews_vector)

          return Global.biasColorScale(angle)
          // return '#fafafa'
          // return Global.divergingColor(d.data.cnn_num / d.data.article_num)
        })
        .style('stroke-width', 0.3)
        .style('opacity', 1)
        .on('click', d => {
          // console.log(Global.polygons_array[d.polygon_index].x_index, Global.polygons_array[d.polygon_index].y_index)
        })
        .append('title')
        .text(d => {
          return d.data.id
        })

      // stroke 改成和地图颜色一样？？现在有的区域stroke看清，有的看不清
      // 


      // return

      hexagon_g.append('path')
        .attr('d', d => {
          let r = self.articleNumScale(d.data.article_num)

          // let r = self.radius

          let points = Global.hexagonGrids.map(p => {
            return [p[0] * r, p[1] * r]
          })
          return 'M' + points.join('L') + 'Z'
        })
        // .attr('visibility', 'hidden')
        .attr('class', 'hexagon_leaf')
        .style('fill', (d, i) => {

          // return fillColour(parent[parent[d.data.id]])
          return Global.divergingColor(d.data.source1_num / d.data.article_num)
        })
        .style('stroke-width', 0)
        .style('stroke', d => {
          return Global.divergingColor(d.data.source1_num / d.data.article_num)
        })
        // .style('stroke', '#b3b3b3')
        // .style('opacity', 0.8)
        .on('click', d => {
          // console.log(Global.polygons_array[d.polygon_index].x_index, Global.polygons_array[d.polygon_index].y_index)
        })
        .append('title')
        .text(d => {
          return Global.source1 + ': ' + d.data.source1_num + ', ' + Global.source2 + ': ' + d.data.source2_num
        })




      // hexagon_g.append('circle')
      //   .attr('r', d => {
      //     return self.articleNumScale(d.data.article_num)
      //   })
      //   .style('fill', '#aaa')
      //   .append('title')
      //   .text(d => d.data.article_num)
      // .append('title')
      // .text(d => {
      //   return d.data.id + ', ' + parent[d.data.id] + ', ' + parent[parent[d.data.id]]
      // })


    },
    drawBorders: function(nodes, dx, dy) {

      let self = this

      let occupied_cells = {}

      let svg = this.svg

      let dir1 = [ // y为基数
        [1, -1], // 右上，逆时针顺序
        [1, 0],
        [1, 1],
        [0, 1],
        [-1, 0],
        [0, -1]
      ]

      // y为偶数

      let dir2 = [
        [0, -1],
        [1, 0],
        [0, 1],
        [-1, 1],
        [-1, 0],
        [-1, -1]
      ]

      for (let i = 0; i < nodes.length; i++) {
        let polygon = Global.polygons_array[nodes[i].polygon_index]
        occupied_cells[polygon.x_index + ',' + polygon.y_index] = i
      }

      // let province_borders = []
      // let country_borders = []
      // 
      let all_borders = d3.range(Global.treeDepth - 1).map(d => [])

      // console.log(occupied_cells)

      // for (let i = 0; i < Global.treeDepth - 1; i++) {
      //   all_borders[i] = []
      // }

      for (let i = 0; i < nodes.length; i++) {
        let polygon = Global.polygons_array[nodes[i].polygon_index]

        let x = polygon.x_index
        let y = polygon.y_index

        let node_id = nodes[i].data.id

        let dir = dir2

        if (y & 1) {
          dir = dir1
        }

        for (let j = 0; j < dir.length; j++) {
          let nx = x + dir[j][0],
            ny = y + dir[j][1]

          if (occupied_cells[nx + ',' + ny] != undefined) { // 空白地区不画边界
            // console.log(occupied_cells[nx + ',' + ny])
            if (occupied_cells[nx + ',' + ny] > i) { // 防止重复计算
              let o_node = nodes[occupied_cells[nx + ',' + ny]]
              let dp = getAncestors(node_id, o_node.data.id)
              // 到了叶子时候，和兄弟之间不画边界
              // if (nodes[i].data.depth - 1 == dp || o_node.data.depth - 1 == dp) {
              //   // do nothing
              // } else {
              //   all_borders[dp].push(getBorderEdge(polygon, j))
              // }
              // console.log(dp)

              if (Global.treeDepth - 1 > dp) { // Global.treeDepth - 1 最小六边形之间不同画边界
                // if ()
                all_borders[dp].push(getBorderEdge(polygon, j))
              }
              // console.log(dp)
              // if (dp == 2) {
              //   province_borders.push(getBorderEdge(polygon, j))
              // }
              // if (dp == 3) {
              //   country_borders.push(getBorderEdge(polygon, j))
              // }
            }
          } else {
            for (let i = 1; i < nodes[i].data.depth - 1; i++) {
              all_borders[i].push(getBorderEdge(polygon, j))
            }
          }
        }
      }

      let border_width_scale = d3.scaleLinear().domain([0, Global.treeDepth - 2]).range([5, 1])

      let border_color_scale = d3.scaleLinear().domain([0, Global.treeDepth]).range([d3.interpolateGreys(0.1), d3.interpolateGreys(0.8)])

      for (let i = all_borders.length - 1; i >= 0; i--) {
        // 先绘制最细节的边界
        let border_paths = extractPath(all_borders[i], i)

        // if (i != 1) {
        //   continue
        // }
        // console.log('border_paths', border_paths)
        if (border_paths.length > 0) {
          svg.append('g')
            .selectAll('path')
            .data(border_paths)
            .enter()
            .append('path')
            .attr('class', 'border ' + 'level_' + i)
            .attr('d', d => {
              let points = d.path.map(a => {
                return [a[0] * Global.dx + dx, a[1] * Global.dy + dy]
              })
              return 'M' + points.join('L')
            })
            .style('stroke-alignment', 'center')
            .style('fill', 'none')
            .style('stroke', d => {

              return '#fff'
              // return border_color_scale(d.depth)
              // if (d.depth % 2) {
              //   return self.area_border_color
              // } else {
              //   return self.area_border_color2
              // }
            })
            // .style("stroke-dasharray", d => {
            //   if (d.depth % 2) {
            //     return '2, 1'
            //   }
            // })
            .style('stroke-width', d => {
              // return 0
              // console.log('depth', border_width_scale(+d.depth))
              return border_width_scale(+d.depth)
            })
        }
      }



      function getAncestors(id1, id2) {
        let iter = 0
        while (Global.id2treeNode[id1].depth > Global.id2treeNode[id2].depth) {
          id1 = Global.id2treeNode[id1].pid
          iter++
          // console.log('1', id1, id2)
          if (iter > 10) {
            console.log('no ancestor')
            break
          }
        }

        iter = 0

        while (Global.id2treeNode[id1].depth < Global.id2treeNode[id2].depth) {
          id2 = Global.id2treeNode[id2].pid
          if (iter > 10) {
            console.log('no ancestor')
            break
          }

          // console.log('2', id1, id2)
        }

        iter = 0

        while (Global.id2treeNode[id1].pid != Global.id2treeNode[id2].pid) {
          id1 = Global.id2treeNode[id1].pid
          id2 = Global.id2treeNode[id2].pid
          if (iter > 10) {
            console.log('no ancestor')
            break
          }

          // console.log(id1, id2)
        }



        return Global.id2treeNode[id1].depth - 1
      }

      function getParents(index1, index2) {
        // let parent = Global.articlesClusters['parent']

        //判断的节点，都在一个层级

        if (parent[index1] == parent[index2]) {
          return 1 // 不用画边界
        }

        if (parent[parent[index1]] == parent[parent[index2]]) {
          return 2 // 省界
        }

        if (parent[parent[parent[index1]]] == parent[parent[parent[index2]]]) {
          return 3 // 国界
        }

        return -1

      }

      function getBorderEdge(polygon, s) {

        return [polygon.grids[s], polygon.grids[(s + 1) % 6]]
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

    drawLegend: function() {
      let self = this

      let div_id = '#overview_left'

      $(div_id).empty()

      let width = $(div_id).width(),
        height = $(div_id).height(),
        padding = { 'left': 5, 'top': 10, 'right': 5, 'bottom': 10 }



      let view_width = width - padding.left - padding.right,
        view_height = height - padding.top - padding.bottom


      let svg = d3.select(div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      let color_g = svg.append('g').attr('transform', 'translate(0, 0)')


      let ticks = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]

      let color_height = view_height * 0.15
      let rect_num = 40
      let color_width = view_width * 0.15
      let color_left = view_width * 0.2
      let color_top = view_height * 0.1

      let color_space = view_width * 0.3

      let ch = color_height / rect_num

      let color1Scale = Global.color1Scale

      let color2Scale = Global.color2Scale

      let source1_g = color_g.append('g')
        .attr('transform', 'translate(' + color_left + ',' + color_top + ')')

      source1_g.append('text')
        .text(Global.source1)
        .style('font-size', '0.8rem')
        .attr('x', color_width / 2)
        .attr('text-anchor', 'middle')
        .attr('y', d => {
          return -10
        })
        .attr('alignment-baseline', 'bottom')


      source1_g.selectAll('rect')
        .data(d3.range(rect_num))
        .enter()
        .append('rect')
        .attr('x', 0)
        .attr('y', d => {
          return d * ch
        })
        .attr('height', ch)
        .attr('width', color_width)
        .style('fill', d => {
          return color1Scale((1 - d / rect_num) / 2 + 0.5)
        })
        .style('stroke', d => {
          return color1Scale((1 - d / rect_num) / 2 + 0.5)
        })


      let source2_g = color_g.append('g')
        .attr('transform', 'translate(' + (color_left + color_width + color_space) + ',' + color_top + '0)')

      source2_g.selectAll('rect')
        .data(d3.range(rect_num))
        .enter()
        .append('rect')
        .attr('x', 0)
        .attr('y', d => {
          return d * ch
        })
        .attr('height', ch)
        .attr('width', color_width)
        .style('fill', d => {
          return color2Scale((1 - d / rect_num) / 2 + 0.5)
        })
        .style('stroke', d => {
          return color2Scale((1 - d / rect_num) / 2 + 0.5)
        })

      source2_g.append('text')
        .text(Global.source2)
        .style('font-size', '0.8rem')
        .attr('x', color_width / 2)
        .attr('text-anchor', 'middle')
        .attr('y', d => {
          return -10
        })
        .attr('alignment-baseline', 'bottom')


      let text_g = color_g.append('g')
        .attr('transform', 'translate(' + (color_left + color_width) + ',' + color_top + '0)')


      let scale = d3.scaleLinear().domain([0.5, 1]).range([rect_num, 0])

      text_g.selectAll('text')
        .data(ticks)
        .enter()
        .append('text')
        .attr('x', color_space / 2)
        .attr('text-anchor', 'middle')
        .attr('y', d => {
          return scale(d) * ch
        })
        .attr('alignment-baseline', 'middle')
        .text(d => {
          return d * 100 + '%'
        })
        .style('font-size', '0.7rem')

      text_g.append('g')
        .selectAll('line')
        .data(ticks)
        .enter()
        .append('line')
        .attr('x1', 0)
        .attr('y1', d => {
          return scale(d) * ch
        })
        .attr('x2', 2)
        .attr('y2', d => {
          return scale(d) * ch
        })
        .style('stroke-width', 0.5)
        .style('stroke', 'black')


      text_g.append('g')
        .selectAll('line')
        .data(ticks)
        .enter()
        .append('line')
        .attr('x1', color_space)
        .attr('y1', d => {
          return scale(d) * ch
        })
        .attr('x2', color_space - 2)
        .attr('y2', d => {
          return scale(d) * ch
        })
        .style('stroke-width', 0.5)
        .style('stroke', 'black')


      // 画大小的legend。。。。。。。。。。。。。。
      // big_diff = 10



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
  top: 0;
  left: 20%;
  border-left: 1px solid #eee;
  width: 80%;
  height: 100%;
  /*background-color: '#ccc'*/
}
.border{
  width: 0;
}

</style>
