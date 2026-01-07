<template>
  <div id='keywords'>
    <div class="view_header">
      Word View
    </div>
    <div id='keywords_content'>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

import { stopwords } from './stopwords.js'

export default {
  name: 'keywords',
  data() {
    return {
      'div_id': '#keywords_content',
      'words': []
    }
  },

  computed: {
    ...mapGetters(['selectHexagon']),
  },

  mounted: function() {
    if (Global.selectedHexagonArticles != null) {
      this.drawCompareWord()
    }
  },

  watch: {
    selectHexagon: function() {
      let self = this
      self.drawCompareWord()
    }
  },
  methods: {
    drawCompareWord: function() {

      let self = this

      $(self.div_id).empty()

      const parseTime = d3.timeParse("%d-%b-%Y %H:%M%p")


      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 20, 'top': 20, 'right': 20, 'bottom': 20 }

      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      self.view_width = view_width
      self.view_height = view_height


      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      self.svg = svg

      let articles = Global.selectedHexagonArticles

      // 0, id, 1: source, '2': title, 3: 'content', '4': entity, '5': keywords, '6': date
      // 

      let keywords_dict = {}

      for (let article of articles) {
        let word_dict = self.getKeywords(article[3])
        let index = 1
        if (article[1] == 'cnn' || article[1] == Global.source1) {
          index = 0
        }
        self.mergeWords(keywords_dict, word_dict, index)
      }

      console.log(keywords_dict)
      // 
      // 

      let words = Object.keys(keywords_dict)

      words.sort((a, b) => {
        return keywords_dict[b][0] + keywords_dict[b][1] - keywords_dict[a][0] - keywords_dict[a][1]
      })

      words = words.slice(0, 100)

      let words_info = words.map(d => {
        return { 'word': d, 'source1_num': keywords_dict[d][0], 'source2_num': keywords_dict[d][1] }
      })

      self.words_info = words_info
      self.forceLayout(words_info, self.drawWords)
    },

    forceLayout: function(words_info, callback) {
      let self = this

      let middle_x = self.view_width / 2

      let y_scale = d3.scaleLinear().domain([0, 25]).range([0, self.view_height])

      let x_scale = d3.scaleLinear().domain([1, 0]).range([0, self.view_width])

      let fontSizeScale = d3.scaleLinear().domain(d3.extent(words_info, d => d.source1_num + d.source2_num)).range([10, 30])

      words_info.forEach(d => {
        d.x = x_scale(d.source1_num / (d.source1_num + d.source2_num))
        d.y = y_scale(d.word[0].charCodeAt() - 'a'.charCodeAt())
        d.width = 20
        d.height = 20
        d.fontSize = fontSizeScale(d.source1_num + d.source2_num)
      })


      const word_g = self.svg.append("g")
        .selectAll("text")
        .data(words_info)
        .join("text")
        .text(d => d.word)
        .attr("x", d => d.x - d.width / 2)
        .attr("y", d => d.y - d.height / 2)
        .style('font-size', d => d.fontSize)
        .style('fill', (d, i) => {
          return Global.divergingColor(d.source1_num / (d.source1_num + d.source2_num))
        })

      // return 

      const simulation = d3.forceSimulation(words_info)
        .force('center', d3.forceCenter(self.view_width / 2, self.view_height / 2))
        .force("collide", d3.forceCollide().radius(15))
        // .force("collide", forceCollide())
        .force("manyBody", d3.forceManyBody().strength(30))
        .alpha(0.1)
      // .force("x", d3.forceX(self.view_width / 2).strength(0.01))
      // .force("y", d3.forceY(self.view_height / 2).strength(0.01))


      console.log(words_info)

      let index = 0
      simulation.on('tick', () => {
        word_g.attr("x", d => d.x - d.width / 2)
          .attr("y", d => d.y - d.height / 2)

        index++

        if (index > 100) {
          simulation.stop()
        }
      })

      let padding = 5

      function forceCollide() {
        let nodes;

        function force(alpha) {
          const quad = d3.quadtree(nodes, d => d.x, d => d.y);
          for (const d of nodes) {
            quad.visit((q, x1, y1, x2, y2) => {
              let updated = false;
              if (q.data && q.data !== d) {
                let x = d.x - q.data.x,
                  y = d.y - q.data.y,
                  xSpacing = padding + (q.data.width + d.width) / 2,
                  ySpacing = padding + (q.data.height + d.height) / 2,
                  absX = Math.abs(x),
                  absY = Math.abs(y),
                  l,
                  lx,
                  ly;

                if (absX < xSpacing && absY < ySpacing) {
                  l = Math.sqrt(x * x + y * y);

                  lx = (absX - xSpacing) / l;
                  ly = (absY - ySpacing) / l;

                  // the one that's barely within the bounds probably triggered the collision
                  if (Math.abs(lx) > Math.abs(ly)) {
                    lx = 0;
                  } else {
                    ly = 0;
                  }
                  d.x -= x *= lx;
                  d.y -= y *= ly;
                  q.data.x += x;
                  q.data.y += y;

                  updated = true;
                }
              }
              return updated;
            });
          }
        }

        force.initialize = _ => nodes = _;

        return force;
      }



    },

    drawWords: function() {

    },

    mergeWords: function(keywords_dict, word_dict, index) {
      for (let word in word_dict) {
        if (keywords_dict[word] == undefined) {
          keywords_dict[word] = [0, 0]
        }
        keywords_dict[word][index] += word_dict[word]
      }
    },

    getKeywords: function(sentences) {
      let word_dict = {}

      let _stopwords = new Set(stopwords)

      for (let s of sentences) {
        let words = s.split(' ')
        for (let word of words) {
          word = word.toLowerCase().replace(/[^a-zA-Z ]/g, "")
          if (_stopwords.has(word)) {
            continue
          }
          if (word_dict[word] == undefined) {
            word_dict[word] = 0
          }
          word_dict[word] += 1
        }
      }
      return word_dict
    },

    layout2: function() {
      let x_ranks = d3.range(0, words.length).sort((a, b) => {
        return keywords_dict[words[b]][0] - keywords_dict[words[a]][0]
      })

      let y_ranks = d3.range(0, words.length).sort((a, b) => {
        return keywords_dict[words[b]][1] - keywords_dict[words[a]][1]
      })


      let x_scale = d3.scaleLinear().domain([0, words.length]).range([view_width, 0]),
        y_scale = d3.scaleLinear().domain([0, words.length]).range([0, view_height])




      svg.append('g')
        .selectAll('text')
        .data(words)
        .enter()
        .append('text')
        .attr('x', (d, i) => {
          return x_scale(x_ranks[i])
        })
        .attr('y', (d, i) => {
          return y_scale(y_ranks[i])
        })
        .text(d => d)
        .style('font-size', '0.8rem')
        .attr('text-anchor', 'middle')
        .attr('alignment-baseline', 'middle')
        .style('fill', (d, i) => {
          return Global.divergingColor((words.length - x_ranks[i]) / (2 * words.length - x_ranks[i] - y_ranks[i])) // rank 和 数字大小相反
        })
        .style('font-weight', 'bold')
    }
  }
}

</script>
<style>
#keywords {
  position: absolute;
  width: 100%;
  height: 100%;
}

#keywords_content {
  position: absolute;
  width: 100%;
  top: 25px;
  bottom: 0px;
}

</style>
