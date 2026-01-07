<template>
  <div id="projection">
    <!-- {{entity_info[0]}} -->
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

export default {
  name: 'EntityRow',
  data() {
    return {
      div_id: '#projection'
    }
  },

  computed: {
    ...mapGetters(['']),
  },

  mounted: function() {
    this.drawProjection()
  },

  watch: {},
  methods: {
    drawProjection: function() {
      let self = this
      $(self.div_id).empty()

      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 10, 'top': 10, 'right': 10, 'bottom': 10 }


      let color1Scale = d3.scaleLinear().domain([0.5, 1]).range(['#edecdb', '#006ca8'])

      let color2Scale = d3.scaleLinear().domain([0.5, 1]).range(['#edecdb', '#c91b17']) // 红色


      let source1Color = color1Scale(0.75)
      let source2Color = color2Scale(0.75)


      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      this.view_width = view_width
      this.view_height = view_height


      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('class', 'canvas')
        .attr('transform', 'translate(' + padding.left + ',' + padding.top + ')')


      let w = 0.3,
        w1 = 0.25,
        w2 = 0.25

      let filename = 'projection_w' + w + '_w1_' + w1 + '_w2_' + w2 + '.csv'

      d3.csv('static/debate/' + filename)
        .then(data => {

          console.log(data[0])

          let cnn_num = 0,
            fox_num = 0

          let x_min = 1000000000,
            x_max = -1000000000,
            y_min = 1000000000,
            y_max = -100000000

          for (let i = 0; i < data.length; i++) {
            let pos = data[i]['pos'].split(',')

            let x = parseFloat(pos[0]),
              y = parseFloat(pos[1])

            data[i]['x'] = x
            data[i]['y'] = y

            x_min = Math.min(x, x_min)
            x_max = Math.max(x, x_max)
            y_min = Math.min(y, y_min)
            y_max = Math.max(y, y_max)

            if (data[i].source == 'cnn') {
              cnn_num++
            } else {
              fox_num++
            }

          }

          console.log('cnn num: ' + cnn_num)
          console.log('fox num: ' + fox_num)

          let scale = Math.min(view_width / (x_max - x_min), view_height / (y_max - y_min))

          let x_m = (x_max + x_min) / 2,
            y_m = (y_max + y_min) / 2

          data.forEach(d => {
            d.x = (d.x - x_m) * scale + view_width / 2
            d.y = (d.y - y_m) * scale + view_height / 2
          })

          svg.selectAll('circle')
            .data(data)
            .enter()
            .append('circle')
            .attr('r', 3)
            .attr('cx', d => d.x)
            .attr('cy', d => d.y)
            .style('fill', d => {
              if (d.source == 'cnn') {
                return source1Color
              } else {
                return source2Color
              }
            })
            .style('opacity', 0.5)
            .append('title')
            .text(d => {
              return d.headline
            })


        })

    }
  }
}

</script>
<style>
#projection {
  position: absolute;
  width: 600px;
  height: 600px;
  border: 1px solid gray;
}

</style>
