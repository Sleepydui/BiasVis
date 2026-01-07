<template>
  <div :class="'entity_element entity_element_' + entity_info['type']" :id="'entity_' + entity_info['id']">
    <!-- {{entity_info[0]}} -->
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

export default {
  name: 'EntityRow',
  props: ['entity_info'],
  data() {
    return {
      'text_ratio': 0.3,
      'bar_ratio': 0.6
    }
  },

  computed: {
    ...mapGetters(['']),
  },

  mounted: function () {
    if (Global.hTree != undefined) {
      this.drawEntityView()
    }
  },

  watch: {},
  methods: {

    drawEntityView: function () {
      let self = this
      let entity_info = this.entity_info


      let id = '#entity_' + entity_info['id']

      let type = entity_info['type'].split('_')[0]

      let f_max_entity_frequency = entity_info['f_max_entity_frequency']

      // let _max_entity_frequency = entity_info['_max_entity_frequency']

      // console.log(entity_info)

      $(id).empty()

      Global.textFont = 'Roboto-Regular'

      let width = entity_info['style'].width,
        height = entity_info['style'].height,
        text_height = 0.7 * 16 + 5,
        bar_h = Global.bar_height,
        middle_x = width / 2


      // let text_width = width * self.text_ratio,

      let bar_width = width * self.bar_ratio / 2,
        text_left = 0




      let svg = d3.select(id).append('svg')
        .attr('width', width)
        .attr('height', height)
        // .attr('transform', 'translate(10,' + 0 + ')')
        .on('click', d => {
          // console.log('select ' + entity_info['entity'])
          // let entity_type = entity_info['entity'] + '_' + type
          if (Global.show_map_view) {
            let index = Global.selectedEntities.indexOf(entity_info['entity'] + '_' + type)
            if (index >= 0) {
              Global.selectedEntities.splice(index, 1)
              // svg.select('.title').attr('text-decoration', 'none')
            } else {
              Global.selectedEntities.push(entity_info['entity'] + '_' + type)
            }
            self.$store.state.selectEntity = Math.random()
          } else {

            d3.selectAll('.entity_name')
              .style('text-decoration', () => {
                return ''
              })
            svg.select('text')
              .style('text-decoration', () => {
                return 'underline'
              })
              .style('text-decoration-color', () => {
                return 'red'
              })

            Global.selectedEntity = entity_info['entity']

            self.$store.state.selectEntityForComparison = Math.random()
          }

          // if (Global.selectedEntity == entity_info[0]) {
          //   Global.selectedEntity = null
          //   self.$store.state.selectEntity = Math.random()
          //   d3.selectAll('.entity_element_' + type).classed('un_selected_row', false)
          // } else {
          //   Global.selectedEntityType = type
          //   Global.selectedEntity = entity_info[0]
          //   self.$store.state.selectEntity = Math.random()
          //   d3.selectAll('.entity_element_' + type).classed('un_selected_row', true)
          //   d3.select(id).classed('un_selected_row', false)
          // }
        })


      svg.append('text')
        .text(entity_info['entity'])
        .style('font-size', '0.75rem')
        .style('font-family', Global.textFont)
        .style('font-weight', 520)
        // .attr('filter', "url(#whiteOutlineEffect)")
        .attr('y', 2)
        .attr('x', width / 2)
        .attr('class', 'title')
        .style('text-decoration', () => {
          let index = Global.selectedEntities.indexOf(entity_info['entity'] + '_' + type)
          if (index >= 0) {
            return 'underline'
          }
        })
        .style('text-decoration-color', () => {
          return 'red'
        })
        .attr('class', 'entity_name')
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'hanging')

      if (Global.mouseAreaStatus != 'over') {

        let w = entity_info['f_source1num'] / f_max_entity_frequency * bar_width

        if (isNaN(w)) {
          w = 0
        }
        // left media 
        svg.append('rect')
          .attr('width', w)
          .attr('height', bar_h)
          .attr('x', middle_x - w - 1)
          .attr('y', text_height)
          // .style('fill', 'url(#stripe1)')
          .style('stroke-width', 0.5)
          .style('stroke', Global.source1Color)
          .style('fill', Global.source1Color)
        // .style('opacity', 0.2)

        svg.append('text')
          .attr('x', middle_x - w - 2)
          .attr('y', text_height)
          .text(entity_info['f_source1num'])
          .style('font-size', '0.5rem')
          .style('font-family', Global.textFont)
          // .style('font-weight', 'bold')
          .attr('dy', bar_h / 2)
          .attr('text-anchor', 'end')
          .attr('alignment-baseline', 'middle')


        w = entity_info['f_source2num'] / f_max_entity_frequency * bar_width

        if (isNaN(w)) {
          w = 0
        }

        svg.append('rect')
          .attr('width', w)
          .attr('height', bar_h)
          .attr('x', middle_x + 1)
          .attr('y', text_height)
          // .style('fill', 'url(#stripe2)')
          .style('stroke-width', 0.5)
          .style('stroke', Global.source1Color)
          .style('fill', Global.source1Color)
        // 
        // .style('opacity', 0.2)


        svg.append('text')
          .attr('x', middle_x + w + 2)
          .attr('y', text_height)
          .text(entity_info['f_source2num'])
          .style('font-size', '0.5rem')
          // .style('font-weight', 'bold')
          .style('font-family', Global.textFont)
          .attr('dy', bar_h / 2)
          .attr('text-anchor', 'start')
          .attr('alignment-baseline', 'middle')

      } else {
      }



      // if (Global.mouseAreaStatus != 'over') {

      //   let w = entity_info['f_source1num'] / f_max_entity_frequency * bar_width

      //   if (isNaN(w)) {
      //     w = 0
      //   }

      //   svg.append('rect')
      //     .attr('width', w)
      //     .attr('height', bar_h)
      //     .attr('x', text_left)
      //     .attr('y', text_height)
      //     .style('fill', 'url(#stripe1)')
      //     .style('stroke-width', 0.5)
      //     .style('stroke', Global.source1Color)
      //   // .style('fill', Global.source1Color)
      //   // .style('opacity', 0.2)

      //   svg.append('text')
      //     .attr('x', text_left + w + 3)
      //     .attr('y', text_height)
      //     .text(entity_info['f_source1num'])
      //     .style('font-size', '0.5rem')
      //     .style('font-family', Global.textFont)
      //     .attr('dy', bar_h / 2)
      //     .attr('text-anchor', 'start')
      //     .attr('alignment-baseline', 'middle')


      //   w = entity_info['f_source2num'] / f_max_entity_frequency * bar_width

      //   if (isNaN(w)) {
      //     w = 0
      //   }

      //   svg.append('rect')
      //     .attr('width', w)
      //     .attr('height', bar_h)
      //     .attr('x', text_left)
      //     .attr('y', text_height + bar_h)
      //     .style('fill', 'url(#stripe2)')
      //     .style('stroke-width', 0.5)
      //     .style('stroke', Global.source1Color)
      //   // .style('fill', Global.source2Color)
      //   // 
      //   // .style('opacity', 0.2)


      //   svg.append('text')
      //     .attr('x', text_left + w + 3)
      //     .attr('y', text_height + bar_h)
      //     .text(entity_info['f_source2num'])
      //     .style('font-size', '0.5rem')
      //     .style('font-family', Global.textFont)
      //     .attr('dy', bar_h / 2 + 2)
      //     .attr('text-anchor', 'start')
      //     .attr('alignment-baseline', 'middle')


      // } else {

      // svg.append('rect')
      //   .attr('width', entity_info['f_source1num'] / f_max_entity_frequency * bar_width)
      //   .attr('height', bar_h)
      //   .attr('x', text_left)
      //   .attr('y', text_height)
      //   .style('fill', Global.source1Color)
      //   .style('opacity', 0.2)

      // svg.append('rect')
      //   .attr('width', entity_info['m_source1num'] / f_max_entity_frequency * bar_width)
      //   .attr('height', bar_h)
      //   .attr('x', text_left)
      //   .attr('y', text_height)
      //   .style('fill', Global.source1Color)


      // svg.append('text')
      //   .attr('x', text_left + entity_info['f_source1num'] / f_max_entity_frequency * bar_width + 3)
      //   .attr('y', text_height)
      //   .text(entity_info['m_source1num'])
      //   .style('font-size', '0.5rem')
      //   .style('font-family', Global.textFont)
      //   .attr('dy', bar_h / 2)
      //   .attr('text-anchor', 'start')
      //   .attr('alignment-baseline', 'middle')

      // // 百分比


      // let text = ''

      // if (entity_info['f_source1num'] != 0) {
      //   text = (entity_info['m_source1num'] / entity_info['f_source1num'] * 100).toFixed(0) + '%'
      // }

      // svg.append('text')
      //   .attr('x', bar_width + 17)
      //   .attr('y', text_height)
      //   .text(text)
      //   .style('font-size', '0.5rem')
      //   .style('font-family', Global.textFont)
      //   .attr('dy', bar_h / 2)
      //   .attr('text-anchor', 'start')
      //   .attr('alignment-baseline', 'middle')



      // svg.append('rect')
      //   .attr('width', entity_info['f_source2num'] / f_max_entity_frequency * bar_width)
      //   .attr('height', bar_h)
      //   .attr('x', text_left)
      //   .attr('y', text_height + bar_h)
      //   .style('fill', Global.source2Color)
      //   .style('opacity', 0.2)



      // svg.append('rect')
      //   .attr('width', entity_info['m_source2num'] / f_max_entity_frequency * bar_width)
      //   .attr('height', bar_h)
      //   .attr('x', text_left)
      //   .attr('y', text_height + bar_h)
      //   .style('fill', Global.source2Color)



      // svg.append('text')
      //   .attr('x', text_left + entity_info['f_source2num'] / f_max_entity_frequency * bar_width + 3)
      //   .attr('y', text_height + bar_h)
      //   .text(entity_info['m_source2num'])
      //   .style('font-size', '0.5rem')
      //   .style('font-family', Global.textFont)
      //   .attr('dy', bar_h / 2 + 2)
      //   .attr('text-anchor', 'start')
      //   .attr('alignment-baseline', 'middle')

      // // 百分比


      // if (entity_info['f_source2num'] != 0) {
      //   text = (entity_info['m_source2num'] / entity_info['f_source2num'] * 100).toFixed(0) + '%'

      // }
      // svg.append('text')
      //   .attr('x', bar_width + 17)
      //   .attr('y', text_height + bar_h)
      //   .text(text)
      //   .style('font-size', '0.5rem')
      //   .style('font-family', Global.textFont)
      //   .attr('dy', bar_h / 2 + 2)
      //   .attr('text-anchor', 'start')
      //   .attr('alignment-baseline', 'middle')

      // }

    }

  }
}

</script>
<style>
.entity_element {
  border-bottom: 0.5px solid #ccc;
  cursor: pointer;
}

.un_selected_row {
  opacity: 0.5;
}
</style>
