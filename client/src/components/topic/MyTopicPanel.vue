<template>
  <div class="topic_panel_box" :id="'parent_' + topicInfo['id']">
    <div class="topic_svg" :id="topicInfo['id']"> </div>
    <!-- <div style="margin-left: 5" class="word_box">
      <span v-for="word in words">
        {{word}}
      </span>
    </div> -->
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

export default {
  name: 'MyTopicPanel',
  props: ['topicInfo'],
  data() {
    return {
      topicsInfo: [],
      words: []
    }
  },

  computed: {
    ...mapGetters([]),
  },

  mounted: function () {
    if (Global.hTree != undefined) {
      this.draw()
    }
  },

  watch: {},
  methods: {
    draw: function () {
      let self = this
      let topicInfo = self.topicInfo
      let height = 30
      let width = $('#topic_panel').width()

      let text_height = 1 * 14 + 5

      let middle_x = width / 2
      // 判断以上参数名是否合理
      // 计算两个日期的间隔函数
      
      let svg = d3.select('#' + topicInfo['id']).append('svg')
        .attr('width', width)
        .attr('height', height)

      svg.append('text')
        .text(self.topicInfo['name'])
        .attr('x', width / 2)
        .attr('y', 2)
        .attr('text-anchor', 'middle')
        // .attr('alignment-baseline', 'middle')
        .attr('alignment-baseline', 'hanging')
        .style('fill', topicInfo['color'])
        .style('font-weight', 'bold')
        .style('font-size', '0.95rem')
        .attr('cursor', 'pointer')
        .on('mouseover', () => {
          if (!Global.show_map_view) {
            return
          }
          if (Global.selectedTopic == null) {
            $('#' + 'parent_' + self.topicInfo['id']).css('border', '2px solid ' + self.topicInfo['color'])
            Global.mouseOverTopic = self.topicInfo['topic']
            self.$store.state.mouseOverTopic = Math.random()
          }
        })
        .on('mouseout', () => {
          if (!Global.show_map_view) {
            return
          }

          if (Global.selectedTopic == null) {
            $('#' + 'parent_' + self.topicInfo['id']).css('border', '1px solid #eee')
            Global.mouseOverTopic = null
            self.$store.state.mouseOutTopic = Math.random()
          }
        })
        .on('click', () => {
          if (!Global.show_map_view) {
            return
          }

          $('#' + 'parent_' + self.topicInfo['id']).css('border', '2px solid ' + self.topicInfo['color'])
          if (Global.selectedTopic != self.topicInfo['topic']) {
            Global.selectedTopic = self.topicInfo['topic']
          } else {
            Global.selectedTopic = null
          }
          self.$store.state.selectTopic = Math.random()
        })

      let bar_max_w = width * 0.30

      let i_scale = d3.scaleLinear().domain([0, Global.max_importance]).range([0, bar_max_w])

      let bar_h = Global.bar_height

      let w = i_scale(topicInfo['importance'][0])

      svg.append('rect')
        .attr('width', w)
        .attr('height', bar_h)
        .style('fill', Global.source1Color)
        // .style('fill', 'url(#stripe1)')
        .style('stroke-width', 0.5)
        .style('stroke', Global.source1Color)
        .attr('x', middle_x - w - 1)
        .attr('y', text_height)

      svg.append('text')
        .attr('x', middle_x - w - 2)
        .attr('y', text_height)
        .text(topicInfo['importance'][0])
        .style('font-size', '0.5rem')
        .style('font-family', Global.textFont)
        .attr('dy', bar_h / 2)
        .attr('text-anchor', 'end')
        .attr('alignment-baseline', 'middle')

      w = i_scale(topicInfo['importance'][1])
      svg.append('rect')
        .attr('width', w)
        .attr('height', bar_h)
        .style('fill', Global.source1Color)
        // .style('fill', 'url(#stripe2)')
        .style('stroke-width', 0.5)
        .style('stroke', Global.source1Color)
        .attr('x', middle_x + 1)
        .attr('y', text_height)

      svg.append('text')
        .attr('x', middle_x + w + 2)
        .attr('y', text_height)
        .attr('dy', bar_h / 2)
        .attr('text-anchor', 'start')
        .attr('alignment-baseline', 'middle')
        .text(topicInfo['importance'][1])
        .style('font-size', '0.5rem')
        .style('font-family', Global.textFont)

    }
    // draw: function() {
    //   let self = this
    //   let topicInfo = self.topicInfo
    //   let height = $('#topic_panel').height() * 0.025
    //   let width = $('#topic_panel').width() * 0.95
    //   let words = topicInfo['words'].filter(d => {
    //     return d != 'hunter' && d != 'donald' && d != '/tass/'
    //   }).slice(0, 20)

    //   words.forEach(d => {
    //     if (d == 'coronavir') {
    //       // console.log("???", d)
    //       d = 'coronavirus'
    //     }
    //     self.words.push(d)
    //   })

    //   // console.log('words', self.words)

    //   // self.words = words

    //   let svg = d3.select('#' + topicInfo['id']).append('svg')
    //     .attr('width', width)
    //     .attr('height', height)

    //   svg.append('text')
    //     .text(self.topicInfo['name'])
    //     .attr('x', 4)
    //     .attr('y', height / 2)
    //     .attr('text-anchor', 'start')
    //     .attr('alignment-baseline', 'middle')
    //     .style('fill', topicInfo['color'])
    //     .style('font-weight', 'bold')
    //     .attr('cursor', 'pointer')
    //     .on('mouseover', d => {
    //       if (!Global.show_map_view) {
    //         return
    //       }
    //       if (Global.selectedTopic == null) {
    //         $('#' + 'parent_' + self.topicInfo['id']).css('border', '2px solid ' + self.topicInfo['color'])
    //         Global.mouseOverTopic = self.topicInfo['topic']
    //         self.$store.state.mouseOverTopic = Math.random()
    //       }
    //     })
    //     .on('mouseout', d => {
    //       if (!Global.show_map_view) {
    //         return
    //       }

    //       if (Global.selectedTopic == null) {
    //         $('#' + 'parent_' + self.topicInfo['id']).css('border', '1px solid #eee')
    //         Global.mouseOverTopic = null
    //         self.$store.state.mouseOutTopic = Math.random()
    //       }
    //     })
    //     .on('click', d => {
    //       if (!Global.show_map_view) {
    //         return
    //       }

    //       $('#' + 'parent_' + self.topicInfo['id']).css('border', '2px solid ' + self.topicInfo['color'])
    //       if (Global.selectedTopic != self.topicInfo['topic']) {
    //         Global.selectedTopic = self.topicInfo['topic']
    //       } else {
    //         Global.selectedTopic = null
    //       }
    //       self.$store.state.selectTopic = Math.random()
    //     })

    //   let bar_max_w = width * 0.65
    //   let bar_left = width * 0.2

    //   let i_scale = d3.scaleLinear().domain([0, Global.max_importance]).range([0, bar_max_w])

    //   let bar_h = height * 0.4
    //   let bar_top = (height - 2 * bar_h) / 2

    //   svg.append('rect')
    //     .attr('width', i_scale(topicInfo['importance'][0]))
    //     .attr('height', bar_h)
    //     // .style('fill', Global.source1Color)
    //     .style('fill', 'url(#stripe1)')
    //     .style('stroke-width', 0.5)
    //     .style('stroke', Global.source1Color)
    //     .attr('x', bar_left)
    //     .attr('y', bar_top)

    //   svg.append('text')
    //     .attr('x', bar_left + i_scale(topicInfo['importance'][0]) + 3)
    //     .attr('y', bar_h / 2 + 2)
    //     .text(topicInfo['importance'][0])
    //     .style('font-size', '0.5rem')
    //     .style('font-family', Global.textFont)
    //     .attr('text-anchor', 'start')
    //     .attr('alignment-baseline', 'middle')

    //   svg.append('rect')
    //     .attr('width', i_scale(topicInfo['importance'][1]))
    //     .attr('height', bar_h)
    //     // .style('fill', Global.source2Color)
    //     .style('fill', 'url(#stripe2)')
    //     .style('stroke-width', 0.5)
    //     .style('stroke', Global.source1Color)
    //     .attr('x', bar_left)
    //     .attr('y', bar_top + bar_h)

    //   svg.append('text')
    //     .attr('x', bar_left + i_scale(topicInfo['importance'][1]) + 3)
    //     .attr('y', bar_top + bar_h)
    //     .attr('dy', bar_h / 2 + 2)
    //     .text(topicInfo['importance'][1])
    //     .style('font-size', '0.5rem')
    //     .style('font-family', Global.textFont)
    //     .attr('text-anchor', 'start')
    //     .attr('alignment-baseline', 'middle')

    // }
  }
}

</script>
<style>
.topic_panel_box {
  left: 0;
  width: calc(100% - 5px);
  border: 1px solid #eeee;
  margin: 2px 2px 2px 2px;
  padding: 2px 2px 2px 2px;
}

.word_box {
  font-size: 0.7rem;
  text-align: left;
}
</style>
