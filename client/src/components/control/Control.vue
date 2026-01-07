<template>
  <div id='control_panel'>
    <div class="view_header">
      Legend View
    </div>
    <div id="control_panel_content">
      <div class="control_element">
        <div> News Media </div>
        <div id="news_legend" class="inner_legend"> </div>
      </div>
      <div class="control_element">
        <div> Articles Bias </div>
        <div id="bias_legend" class="inner_legend"> </div>
      </div>
      <div class="control_element">
        <div> Hexagon Size </div>
        <div id="hexagon_legend" class="inner_legend"> </div>
      </div>
      <!--       <div class="control_element" style="position: absolute; top: 60%; width: 100%">
        <div> Map Level </div>
        <div style="float: left; padding-left: 9px; padding-top: 9px">
          {{zoom_value}}
        </div>
        <div id='map_level_control' :style="{'width': '100%', 'position': 'absolute', 'left': left_text + 'px'}">
          <el-row>
            <el-col :span="4">
            </el-col>
            <el-col :span="16">
              <div>
                <el-slider v-model="zoom_value" :step="1" :max="max_zoom" :min="min_zoom" @change="changeZoomLevel()" show-stops>
                </el-slider>
              </div>
            </el-col>
            <el-col :span="4">
            </el-col>
          </el-row>
        </div>
      </div> -->
      <div class="control_element" style="position: absolute; top: 72%; width: 100%">
        <el-row>
          <el-col :span="12">
            <div> Region_Color </div>
          </el-col>
          <el-col :span="4">
            <div id='region_color_control'>
              <el-checkbox v-model="checked" @change="showRegionColor()"></el-checkbox>
            </div>
          </el-col>
        </el-row>
      </div>
      <div class="control_element" style="position: absolute; top: 83%; width: 100%;">
        <el-row>
          <el-col :span="12">
            <div> Keywords </div>
          </el-col>
          <el-col :span="4">
            <div id='keywords_control'>
              <el-checkbox v-model="keywords_checked" @change="showKeywords()"></el-checkbox>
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
  name: 'control',
  data() {
    return {
      left_text: 50,
      rect_num: 60,
      zoom_value: 2,
      max_zoom: 1,
      min_zoom: 1,
      checked: true,
      keywords_checked: true,
      source1media: true,
      source2media: true

    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida', 'finishMapLoading']),
  },

  mounted: function() {
    Global.keywordsShown = true
    if (Global.hTree != undefined) {
      this.drawNewsLegend()
      this.drawBiasLegend()
      this.drawHexagonLegend()
      // this.drawLegend()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      // this.init()
      this.max_zoom = Global.treeDepth - 1
      this.drawNewsLegend()
      this.drawBiasLegend()
    },
    finishMapLoading: function() {
      this.drawHexagonLegend()
    }
  },
  methods: {

    // init: function() {
    //   let self = this
    //   self.max_zoom = Global.treeDepth
    //   $('#zoom_in').on('click', () => {
    //     if (Global.current_shown_level < Global.treeDepth) {
    //       Global.current_shown_level++
    //       self.zoom_value = Global.current_shown_level
    //       Navigation.adjustShownLevels(self)
    //       // Keynode.showKeynodes(self)
    //     }
    //   })

    //   $('#zoom_out').on('click', () => {
    //     if (Global.current_shown_level > 1) {
    //       Global.current_shown_level--
    //       self.zoom_value = Global.current_shown_level
    //       Navigation.adjustShownLevels(self)
    //       // Keynode.showKeynodes(self)
    //     }
    //   })
    // },
    // 
    drawNewsLegend: function() {
      let self = this

      let div_id = '#news_legend'

      $(div_id).empty()

      let width = $('#control_panel_content').width(),
        height = $('#control_panel_content').height() * 0.2,
        padding = { 'left': 0, 'top': 2, 'right': 2, 'bottom': 5 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      let svg = d3.select(div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      let color_g = svg.append('g').attr('transform', 'translate(0, 0)')


      let ticks = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]

      let color_height = $('#control_panel_content').height() * 0.045
      let rect_num = this.rect_num
      let color_left = this.left_text
      let color_width = (view_width - this.left_text) * 0.9
      let color_top = 0

      let color_space = view_height * (1 - 0.3 * 2)

      let cw = color_width / rect_num

      let color1Scale = Global.color1WordScale

      let color2Scale = Global.color2WordScale

      let source1_g = color_g.append('g')
        .attr('transform', 'translate(' + color_left + ',' + color_top + ')')

      source1_g.append('text')
        .text(Global.source1)
        .style('font-size', '0.8rem')
        .attr('x', -2)
        .attr('text-anchor', 'end')
        .attr('y', d => {
          return color_height / 2
        })
        .attr('alignment-baseline', 'middle')
        .style('font-size', '0.7rem')
        .attr('cursor', 'pointer')
        .on('click', () => {
          self.source1media = !self.source1media
          if (self.source1media) {
            source1_g.select('.source1_line').attr('visibility', 'visible')
          } else {
            source1_g.select('.source1_line').attr('visibility', 'hidden')
          }
          self.$store.state.selectMedia = Math.random()
          Global.selectedMedia['1'] = self.source1media
        })

      source1_g.append('line')
        .attr('x1', -2)
        .attr('y1', color_height)
        .attr('x2', -1 * color_left * 0.8)
        .attr('y2', color_height)
        .attr('class', 'source1_line')
        .style('stroke-width', 2)
        .style('stroke', Global.source1Color)


      source1_g.selectAll('rect')
        .data(d3.range(rect_num))
        .enter()
        .append('rect')
        .attr('x', d => {
          return d * cw
        })
        .attr('y', d => {
          return 0
        })
        .attr('height', color_height)
        .attr('width', cw)
        .style('fill', d => {
          return color1Scale((d / rect_num) / 2 + 0.5)
        })
        .style('stroke', d => {
          return color1Scale((d / rect_num) / 2 + 0.5)
        })


      let source2_g = color_g.append('g')
        .attr('transform', 'translate(' + (color_left) + ',' + (color_top + color_space + color_height) + ')')

      source2_g.selectAll('rect')
        .data(d3.range(rect_num))
        .enter()
        .append('rect')
        .attr('x', d => {
          return d * cw
        })
        .attr('y', d => {
          return 0
        })
        .attr('height', color_height)
        .attr('width', cw)
        .style('fill', d => {
          return color2Scale((d / rect_num) / 2 + 0.5)
        })
        .style('stroke', d => {
          return color2Scale((d / rect_num) / 2 + 0.5)
        })

      source2_g.append('text')
        .text(Global.source2)
        .style('font-size', '0.8rem')
        .attr('x', -2)
        .attr('text-anchor', 'end')
        .attr('y', d => {
          return color_height / 2
        })
        .attr('alignment-baseline', 'middle')
        .style('font-size', '0.7rem')
        .on('click', () => {
          self.source2media = !self.source2media
          if (self.source2media) {
            source2_g.select('.source2_line').attr('visibility', 'visible')
          } else {
            source2_g.select('.source2_line').attr('visibility', 'hidden')
          }
          self.$store.state.selectMedia = Math.random()
          Global.selectedMedia['2'] = self.source2media
        })
        .attr('cursor', 'pointer')



      source2_g.append('line')
        .attr('x1', -2)
        .attr('y1', color_height)
        .attr('x2', -1 * color_left * 0.8)
        .attr('y2', color_height)
        .attr('class', 'source2_line')
        .style('stroke-width', 2)
        .style('stroke', Global.source2Color)




      let text_g = color_g.append('g')
        .attr('transform', 'translate(' + (color_left) + ',' + (color_top + color_height) + ')')


      let scale = d3.scaleLinear().domain([0.5, 1]).range([0, rect_num])

      text_g.selectAll('text')
        .data(ticks)
        .enter()
        .append('text')
        .attr('y', color_space / 2)
        .attr('text-anchor', 'middle')
        .attr('x', d => {
          return scale(d) * cw
        })
        .attr('alignment-baseline', 'middle')
        .text(d => {
          return d * 100 + '%'
        })
        .style('font-size', '0.6rem')

      text_g.append('g')
        .selectAll('line')
        .data(ticks)
        .enter()
        .append('line')
        .attr('y1', 0)
        .attr('x1', d => {
          return scale(d) * cw
        })
        .attr('y2', 2)
        .attr('x2', d => {
          return scale(d) * cw
        })
        .style('stroke-width', 0.5)
        .style('stroke', 'black')


      text_g.append('g')
        .selectAll('line')
        .data(ticks)
        .enter()
        .append('line')
        .attr('y1', color_space)
        .attr('x1', d => {
          return scale(d) * cw
        })
        .attr('y2', color_space - 2)
        .attr('x2', d => {
          return scale(d) * cw
        })
        .style('stroke-width', 0.5)
        .style('stroke', 'black')
    },

    drawBiasLegend: function() {
      let div_id = '#bias_legend'

      $(div_id).empty()

      let width = $('#control_panel_content').width(),
        height = $('#control_panel_content').height() * 0.1,
        padding = { 'left': 0, 'top': 2, 'right': 2, 'bottom': 2 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      let svg = d3.select(div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      let color_g = svg.append('g').attr('transform', 'translate(0, 0)')


      let ticks = [0, 0.5, 1]

      let color_height = $('#control_panel_content').height() * 0.045
      let rect_num = this.rect_num
      let color_left = this.left_text
      let color_width = (view_width - this.left_text) * 0.9
      let color_top = 0

      let cw = color_width / rect_num

      let color1Scale = Global.biasColorScale


      let source1_g = color_g.append('g')
        .attr('transform', 'translate(' + color_left + ',' + color_top + ')')


      source1_g.selectAll('rect')
        .data(d3.range(rect_num))
        .enter()
        .append('rect')
        .attr('x', d => {
          return d * cw
        })
        .attr('y', d => {
          return 0
        })
        .attr('height', color_height)
        .attr('width', cw)
        .style('fill', d => {
          return color1Scale(d / rect_num * 180)
        })
        .style('stroke', d => {
          return color1Scale(d / rect_num * 180)
        })



      let text_g = color_g.append('g')
        .attr('transform', 'translate(' + (color_left) + ',' + (color_top + color_height) + ')')


      let scale = d3.scaleLinear().domain([0, 1]).range([0, rect_num])

      text_g.selectAll('text')
        .data(ticks)
        .enter()
        .append('text')
        .attr('y', 5)
        .attr('text-anchor', 'middle')
        .attr('x', d => {
          return scale(d) * cw
        })
        .attr('alignment-baseline', 'hanging')
        .text(d => {
          return d
        })
        .style('font-size', '0.6rem')

      text_g.append('g')
        .selectAll('line')
        .data(ticks)
        .enter()
        .append('line')
        .attr('y1', 0)
        .attr('x1', d => {
          return scale(d) * cw
        })
        .attr('y2', 2)
        .attr('x2', d => {
          return scale(d) * cw
        })
        .style('stroke-width', 0.5)
        .style('stroke', 'black')



    },

    drawHexagonLegend: function() {

      let self = this
      let div_id = '#hexagon_legend'

      $(div_id).empty()

      let width = $('#control_panel_content').width(),
        height = $('#control_panel_content').height() * 0.09,
        padding = { 'left': 0, 'top': 2, 'right': 2, 'bottom': 2 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      let svg = d3.select(div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')


      let domains = Global.articleNumScale.domain()

      let max_num = domains[domains.length - 1]

      let ticks = [1, Math.floor(max_num / 2), max_num]


      let hg = svg.selectAll('g')
        .data(ticks)
        .enter()
        .append('g')
        .attr('transform', (d, i) => {
          return 'translate(' + (self.left_text + width * 0.2 * (i)) + ',' + view_height / 3 + ')'
        })


      hg.append('path')
        .attr('d', d => {
          let r = Global.articleNumScale(d) * 1.2
          let points = Global.hexagonGrids.map(p => {
            return [p[0] * r, p[1] * r]
          })
          return 'M' + points.join('L') + 'Z'
        })
        .style('fill', '#ccc')


      hg.append('text')
        .text(d => d)
        .attr('y', Global.radius * 0.6)
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'hanging')
        .style('font-size', '0.6rem')


    },

    showRegionColor: function() {

      let self = this

      console.log('check region color')

      Global.regionColorShown = self.checked

      self.$store.state.adjustRegionColor = Math.random()
    },

    showKeywords: function() {
      let self = this

      console.log('check keywords')

      Global.keywordsShown = self.keywords_checked

      self.$store.state.adjustKeywords = Math.random()

    },

    changeZoomLevel: function() {
      let self = this

      console.log('adjust map level')

      Global.current_shown_level = self.zoom_value

      self.$store.state.changeMapLevel = Math.random()

    }
  }
}

</script>
<style>
#control_panel {
  position: absolute;
  /*background-color: #f0f0f0;*/
  width: 100%;
  height: 100%;

}

#control_panel_content {
  position: absolute;
  top: 25px;
  width: 100%;
  bottom: 0px;
  font-family: Roboto;
  font-size: 0.8rem;
  text-align: left;
  overflow-y: auto;
  overflow-x: hidden;
}

.control_element {
  padding-top: 2px;
  padding-left: 5px;
}

.inner_legend {
  margin-top: 5px;
  margin-bottom: 5px;
}

</style>
