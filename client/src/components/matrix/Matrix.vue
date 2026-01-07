<template>
  <div id='matrix'>
    <div class="view_header">
      Matrix View
    </div>
    <div id="matrix_content">
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

export default {
  name: 'matrix',
  data() {
    return {
      'div_id': '#matrix_content'
    }
  },

  computed: {
    ...mapGetters(['selectHexagon']),
  },

  mounted: function() {
    if (Global.selectedHexagonArticles != null) {
      this.drawMatrix()
    }
  },

  watch: {
    selectHexagon: function() {
      let self = this
      self.drawMatrix()
    }
  },
  methods: {
    drawMatrix: function() {

      let self = this

      $(self.div_id).empty()

      const parseTime = d3.timeParse("%d-%b-%Y %H:%M%p")

      // 0, id, 1: source, '2': title, 3: 'content', '4': entity, '5': keywords, '6': date
      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 20, 'top': 20, 'right': 20, 'bottom': 20 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      let article_num = Global.selectedHexagonArticles.length


      let articles = Global.selectedHexagonArticles

      articles.sort((a, b) => {
        return a[6] - b[6]
        // return new Date(a[6]) - new Date(b[6])
      })




      // console.log(articles)


      self.getSimilarityMatrix(articles.map(d => d[0]), draw)

      // console.log('vector', articles_matrix)


      function draw(articles_matrix) {


        console.log('article', articles_matrix)
        let svg = d3.select(self.div_id).append('svg')
          .attr('width', width)
          .attr('height', height)
          .append('g')
          .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')


        let rect_size = Math.min(view_width, view_height) / article_num

        if (rect_size > view_width * 0.15) {
          rect_size = view_width * 0.15
        }

        let contentScale = d3.scaleSqrt().domain([0, d3.max(articles, d => d[3].length)])
          .range([0, rect_size * 0.4])

        // rect_size = Math.max(view_width * 0.3, rect_size)



        let metrics = ['h', 'c', 'e', 't']

        for (let i = 0; i < article_num; i++) {
          for (let j = i; j < article_num; j++) {
            let fill_color = 'white'
            let stroke_color = '#ccc'
            if (i != j) {

              let cell_g = svg.append('g')
                .datum({ 'source1': i, 'source2': j })
                .attr('transform', 'translate(' + i * rect_size + ',' + j * rect_size + ')')
                .attr('id', d => {
                  return 'source1' + d.source1 + 'source2' + d.source2
                })
                .on('click', d => {
                  // console.log(d)
                  d3.selectAll('.matrix_rect').style('stroke', stroke_color)
                  d3.select('#' + 'source1' + d.source1 + 'source2' + d.source2).select('.matrix_rect').style('stroke', '#666')
                  Global.comparedArticles = [articles[d.source1], articles[d.source2]]
                  self.$store.state.compareArticle = Math.random()
                })


              cell_g.append('rect')
                .attr('x', 1)
                .attr('y', 1)
                .attr('width', rect_size - 2)
                .attr('height', rect_size - 2)
                .style('fill', 'white')
                .style('stroke', stroke_color)
                .attr('class', 'matrix_rect')



              let h_space = rect_size * 0.2,
                v_space = rect_size * 0.2,
                w = (rect_size - h_space * 2) / metrics.length,
                h = (rect_size - v_space * 2)

              let scale = d3.scaleLinear().domain([0, 1]).range([1, h])

              let info = articles_matrix[i][j]

              cell_g.append('g')
                .attr('transform', 'translate(' + h_space + ',' + v_space + ')')
                .selectAll('rect')
                .data(metrics)
                .enter()
                .append('rect')
                .attr('x', (d, i) => {
                  return i * w
                })
                .attr('y', (d, i) => {
                  return h - scale(info[d])
                })
                .attr('width', w)
                .attr('height', (d, i) => {
                  return scale(info[d])
                })
                .style('fill', '#ccc')

            } else {

              let cell_g = svg.append('g')
                .datum({ 'source1': i, 'source2': j })
                .attr('transform', 'translate(' + i * rect_size + ',' + j * rect_size + ')')


              cell_g.append('rect')
                .attr('x', 1)
                .attr('y', 1)
                .attr('width', rect_size - 2)
                .attr('height', rect_size - 2)
                .style('fill', fill_color)
                .style('stroke', stroke_color)
                .style('stroke-dasharray', 5)

              // console.log('size', articles[i][3].length, contentScale(articles[i][3].length))
              cell_g.append('circle')
                .attr('cx', rect_size / 2)
                .attr('cy', rect_size / 2)
                .attr('r', contentScale(articles[i][3].length))
                .style('fill', () => {
                  if (articles[i][1] == 'cnn') {
                    return Global.source1Color
                  }
                  return Global.source2Color
                })

            }
          }
        }



        let article_info_g = svg.append('g')
          .selectAll('g')
          .data(articles)
          .enter()
          .append('g')
          .attr('transform', (d, i) => {
            return 'translate(' + (i + 1) * rect_size + ',' + i * rect_size + ')'
          })




        article_info_g.append('text')
          .text(d => d[2])
          .attr('x', 2)
          .attr('y', rect_size / 2)
          .attr('text-anchor', 'start')
          .attr('alignment-baseline', 'middle')
          .style('font-size', '0.5rem')
          .style('fill', d => {
            if (d[1] == 'cnn') {
              return Global.divergingColor(1)
            } else {
              return Global.divergingColor(0)
            }
          })
          .style('font-weight', 'bold')
          .append('title')
          .text(d => d[1])
      }




    },

    getSimilarityMatrix: function(a_ids, callback) {
      // headline similarity, content similarity, entity similarity, time similarity

      let self = this

      let paramsObj = { 'article_ids': a_ids }
      let Url = 'getArticlesSimilarity'

      console.log(a_ids)
      CommunicateWithServer('get', paramsObj, Url, data => {
        console.log(data)
        callback(data['similarity_matrix'])
      })


      // let articles_matrix = d3.range(0, a_ids.length).map(d => {
      //   return d3.range(0, a_ids.length).map(d => 0)
      // })

      // for (let i = 0; i < a_ids.length; i++) {
      //   for (let j = i + 1; j < a_ids.length; j++) {
      //     articles_matrix[i][j] = { 'h': Math.random(), 'c': Math.random(), 'e': Math.random(), 't': Math.random() }
      //   }
      // }

      // return articles_matrix
    }
  }
}

</script>
<style>
#matrix {
  position: absolute;
  width: 100%;
  height: 100%;
}

#matrix_content {
  position: absolute;
  width: 100%;
  top: 25px;
  bottom: 0px;
}

</style>
