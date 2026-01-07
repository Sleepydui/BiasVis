<template>
  <div id='article_table_inner'>
    <div class="view_header">
      Articles List
      <span style="margin-left: 20px; font-size: 0.8rem">
        {{ article_num_info }}
      </span>
      <div style="display: inline-block; margin-right: 0px;">
        <span style="font-weight: bold; cursor: pointer;" @click="goBackTable">
          <i class="el-icon-back"></i>
        </span>
      </div>
    </div>
    <div id="article_table_content" v-show="tableShow">
      <b-table id="my-table" :items="tableData" :per-page="perPage" :current-page="currentPage" :fields="fields" small @row-clicked="onRowClick" selectable ref="selectableTable">
        <template #cell(title)="data">
          <div class="cell-content">{{ data.value }}</div>
        </template>
      </b-table>
    </div>
    <div id='table_foot' v-show="tableShow">
      <!-- <div style="font-size: 0.8rem; ">
        {{source1 }}: {{ source1_num}} <span> &nbsp; &nbsp; &nbsp; </span>
        {{source2 }}: {{ source2_num}}
      </div> -->
      <b-pagination v-model="currentPage" :total-rows="rows" :per-page="perPage" aria-controls="my-table" size="sm" align="center"></b-pagination>
    </div>
    <div id="article_graph" v-show="graphShow">
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

import { calTextSim } from './process.js'

export default {
  name: 'matrix',
  data() {
    return {
      'div_id': '#article_table_content',
      perPage: 5,
      currentPage: 1,
      source1: 'cnn',
      source2: 'foxnews',
      source1_num: 0,
      source2_num: 0,
      kongge: ' ',
      fields: [{ 'key': 'source', 'sortable': true }, { 'key': 'title' }, { 'key': 'date', 'sortable': true }],
      tableData: [{ 'source': 'sdfs', 'title': 'dsf', 'date': 'dsf' }],
      selectedRows: [],
      article_num_info: '000',
      tableShow: false,
      graphShow: true,
      graphDone: false,
      tableDone: false,
    }
  },

  computed: {
    ...mapGetters(['selectHexagon', 'getTwoNewsMeida', 'changeArticleSim']),
    rows() {
      return this.tableData.length
    },
    // selectedRows() {
    //   return this.items.filter(item => item.selected)
    // }
  },

  mounted: function() {
    if (Global.selectedHexagonArticles != null) {
      if (this.tableShow) {
        this.process()
      } else {
        this.drawGraph()
      }

    }

  },

  watch: {
    selectHexagon: function() {
      let self = this
      self.source1 = Global.source1
      self.source2 = Global.source2
      self.source1_num = 0
      self.source2_num = 0
      self.selectedRows = []
      self.tableData = []
      if (this.tableShow) {
        this.process()

      } else {
        this.drawGraph()
      }
    },
    changeArticleSim: function() {
      this.drawGraph()
    }
  },
  methods: {
    process: function() {
      this.tableDone = true

      let self = this
      const parseTime = d3.timeParse("%d-%b-%Y %H:%M%p")
      const formatTime = d3.timeFormat("%Y-%m-%d")


      // 0, id, 1: source, '2': title, 3: 'content', '4': entity, '5': keywords, '6': date
      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 20, 'top': 20, 'right': 20, 'bottom': 20 }

      let view_width = width - padding.left - padding.right,
        view_height = height - padding.top - padding.bottom


      let article_num = Global.selectedHexagonArticles.length


      let articles = Global.selectedHexagonArticles

      self.perPage = Math.floor(($("#article_table_content").height() - $('#table_foot').height()) / 50)

      self.id2article = {}



      articles.sort((a, b) => {
        return a[Global.dateIndex] - b[Global.dateIndex]
        // return new Date(a[6]) - new Date(b[6])
      })

      self.tableData = []

      articles.forEach(d => {
        self.id2article[d[0]] = d

        if (d[Global.sourceIndex] == Global.source1name) {
          self.source1_num++
        } else {
          self.source2_num++
        }
        self.tableData.push(getTableItem(d))
      })

      this.article_num_info = Global.source1 + ': ' + self.source1_num + '  ' + Global.source2 + ': ' + self.source2_num

      // console.log(self.tableData)


      // self.getSimilarityMatrix(articles.map(d => d[0]))



      function getTableItem(d) {
        let item = {}

        item['id'] = d[0]
        item['source'] = changeSourceName(d[Global.sourceIndex])
        item['title'] = d[Global.titleIndex]
        item['date'] = formatTime(new Date(d[Global.dateIndex]))
        item['selected'] = false

        return item

      }

      function changeSourceName(name) {
        if (name == Global.source1name) {
          return Global.source1
        }
        return Global.source2
      }


    },

    drawGraph: function() {

      let self = this
      this.graphDone = true

      $('#article_graph').empty()

      let articles = Global.selectedHexagonArticles
      let source1_articles = articles.filter(d => {
        return d[Global.sourceIndex] == Global.source1name
      })
      let source2_articles = articles.filter(d => {
        return d[Global.sourceIndex] == Global.source2name
      })

      self.source1_num = source1_articles.length
      self.source2_num = source2_articles.length

      this.article_num_info = Global.source1 + ': ' + self.source1_num + '  ' + Global.source2 + ': ' + self.source2_num

      let nodes = Global.selectedHexagonArticles.map(d => {
        return {
          'id': d[0],
          'source': d[Global.sourceIndex],
          'text_length': self.getArticleLength(d[Global.contentIndex])
        }
      })

      let links = []

      for (let i = 0; i < source1_articles.length; i++) {
        let a1 = source1_articles[i]
        for (let j = 0; j < source2_articles.length; j++) {
          let a2 = source2_articles[j]
          let sim = calTextSim(a1[Global.contentIndex], a2[Global.contentIndex]) // 匹配句子的数量
          links.push({ 'source': a1[0], 'target': a2[0], 'weight': sim })
        }
      }

      links = links.filter(d => d.weight > 0)

      let line_width = d3.scaleLinear().domain(d3.extent(links, d => d.weight)).range([2, 6])

      let width = $('#article_graph').width(),
        height = $('#article_graph').height(),
        padding = { 'left': 20, 'top': 20, 'right': 20, 'bottom': 20 }

      let view_width = width - padding.left - padding.right,
        view_height = height - padding.top - padding.bottom

      // console.log(view_width / 2, view_height / 2)


      const simulation = d3.forceSimulation(nodes)
        .force("link", d3.forceLink(links).id(d => d.id).distance(d => { return 50 / d.weight }))
        .force("charge", d3.forceManyBody().strength(-300))
        .force('collision', d3.forceCollide().radius(d => d.radius))
        .force("center", d3.forceCenter(view_width / 2, view_height / 2))

      let svg = d3.select("#article_graph").append("svg")
        .attr("width", width)
        .attr("height", height)
        .append('g')
        .attr("transform", "translate(" + padding.left + "," + padding.top + ")")




      let lines = svg.selectAll('line')
        .data(links)
        .enter()
        .append('line')
        .attr('x1', d => d.source.x)
        .attr('x2', d => d.target.x)
        .attr('y1', d => d.source.y)
        .attr('y2', d => d.target.y)
        .attr('stroke', d => {
          return Global.lineColor
          // return '#bcbcbc'
        })
        .attr('class', 'similar_links')
        .attr('id', (d, i) => {
          return 'link' + d.source.id + '_' + d.target.id
        })
        .attr('stroke-width', d => {
          return line_width(d.weight)
          // return widthScale(d.weight)
        })
        .on('click', d => {
          svg.selectAll('.similar_links').style('opacity', 0.2)
          svg.select('#link' + d.source.id + '_' + d.target.id).style('opacity', 1)
          svg.selectAll('.article_node').style('opacity', 0.2)
          svg.select('#article_node' + d.source.id).style('opacity', 1)
          svg.select('#article_node' + d.target.id).style('opacity', 1)
          Global.comparedArticles = [Global.articleDetails[d.source.id], Global.articleDetails[d.target.id]]
          self.$store.state.compareArticle = Math.random()
        })

      lines
        .append('title')
        .text(d => d.weight)

      const node_size = d3.scaleSqrt().domain(d3.extent(nodes, d => d.text_length)).range([4, 10])
      nodes.forEach(d => {
        d.radius = node_size(d.text_length)
      })

      let circles = svg.selectAll('circle')
        .data(nodes)
        .enter()
        .append('circle')
        .attr('r', d => {
          return d.radius
        })
        .attr('fill', d => {
          if (d.source == Global.source1name) {
            return Global.source1Color
          }
          return Global.source2Color
        })
        .attr('class', 'article_node')
        .attr('id', d => {
          return 'article_node' + d.id
        })
        .on('click', d => {
          svg.selectAll('.similar_links').style('opacity', 0.2)
          svg.selectAll('.article_node').style('opacity', 0.2)
          svg.select('#article_node' + d.id).style('opacity', 1)
          Global.comparedArticles = [Global.articleDetails[d.id]]
          self.$store.state.compareArticle = Math.random()
        })

      simulation
        .on('tick', ticked)

      function ticked() {
        circles
          .attr('cx', d => {
            if (d.x - d.radius < 0) {
              d.x = d.radius
            }
            if (d.x + d.radius > view_width) {
              d.x = view_width - d.radius
            }
            // console.log(d.x)
            return d.x
          })
          .attr('cy', d => {
            if (d.y - d.radius < 0) {
              d.y = d.radius
            }
            if (d.y + d.radius > view_height) {
              d.y = view_height - d.radius
            }
            return d.y
          })

        lines
          .attr('x1', d => d.source.x)
          .attr('x2', d => d.target.x)
          .attr('y1', d => d.source.y)
          .attr('y2', d => d.target.y)

      }
    },

    getArticleLength: function(article) {
      let l = 0
      article.forEach(para => {
        para.forEach(s => {
          l = l + s.length
        })
      })
      return l
    },

    goBackTable: function() {
      if (this.tableShow) {
        this.tableShow = false
        this.graphShow = true
        if (!this.graphDone) {
          this.drawGraph()
        }
      } else {
        this.tableShow = true
        this.graphShow = false
        if (!this.tableDone) {
          this.process()
        }
      }
    },



    // tbodyRowClass(item) {
    //   /* Style the row as needed */
    //   if (item.selected) {
    //     return ["b-table-row-selected", "table-primary", "cursor-pointer"]
    //   } else {
    //     return ["cursor-pointer"]
    //   }
    // },


    onRowClick: function(item, index, event) {
      let self = this
      // if (item.selected) {
      //   this.$set(item, 'selected', false)
      // } else {
      //   this.$set(item, 'selected', true)
      // }
      // self.$store.state.compareArticle = Math.random()
      // return 
      item['selected'] = !item['selected']

      console.log('topic of article', item['id'], Global.id2topics[item['id']])

      // Global.id2Topics[item['id']].forEach(tt => {
      //   console.log(item['id'], tt[0], tt[1])
      // })

      if (item['selected']) {
        if (self.selectedRows.indexOf(item['id']) < 0) {
          self.selectedRows.push(item['id'])
        }
      } else {
        if (self.selectedRows.indexOf(item['id']) >= 0) {
          self.selectedRows.splice(self.selectedRows.indexOf(item['id']), 1)
        }
      }

      if (self.selectedRows.length == 0) {

      } else {

        if (self.selectedRows.length == 1) {
          // 依据选中行，把其它元素依据内容相似度排序
          let id = self.selectedRows[0]
          // console.log(self.articles_similarity)
          // self.tableData.sort((a, b) => {
          //   // console.log(a['id'], b['id'], id)
          //   return self.articles_similarity[id][b['id']]['c'] - self.articles_similarity[id][a['id']]['c']
          // })
          // console.log(self.tableData)

          // self.$refs.selectableTable.selectRow(0)

        } else {
          // self.$refs.selectableTable.clearSelected()
          for (let i = 0; i < self.selectedRows.length - 2; i++) {
            // console.log(self.getIndex(self.selectedRows[i]))
            let index = self.getIndex(self.selectedRows[i])
            self.$refs.selectableTable.unselectRow(index)
            self.tableData[index].selected = false
          }
          self.selectedRows = self.selectedRows.slice(self.selectedRows.length - 2, self.selectedRows.length)
        }
      }

      Global.comparedArticles = self.selectedRows.map(d => {
        return self.id2article[d]
      })
      self.$store.state.compareArticle = Math.random()

    },

    getIndex: function(id) {
      let self = this

      for (let i = 0; i < self.tableData.length; i++) {
        if (self.tableData[i].id == id) {
          return i
        }
      }
    },

    getSimilarityMatrix: function(a_ids) {
      let self = this

      let paramsObj = { 'article_ids': a_ids }
      let Url = 'getArticlesSimilarity'
      let articles_similarity = {}

      a_ids.forEach(d => {
        articles_similarity[d] = {}
        articles_similarity[d][d] = {
          'h': 1,
          'c': 1,
          'e': 1,
          't': 1
        }
      })

      // ['h', 'c', 'e', 't']
      // head, content, entity, time, similarity

      // console.log(a_ids)
      CommunicateWithServer('get', paramsObj, Url, data => {
        // console.log(data)
        // 
        // callback(data['similarity_matrix'])
        // console.log(data)
        for (let i = 0; i < data['similarity_matrix'].length; i++) {
          for (let j = i + 1; j < data['similarity_matrix'].length; j++) {
            articles_similarity[a_ids[i]][a_ids[j]] = articles_similarity[a_ids[j]][a_ids[i]] = data['similarity_matrix'][i][j]
          }
        }
        console.log('articles_similarity')
        self.articles_similarity = articles_similarity
      })

    }
  }
}

</script>
<style>
#article_table_content {
  position: absolute;
  top: 25px;
  width: 100%;
  height: calc(100% - 25px);
  font-size: 0.8rem;
  color: gray;
}

#article_graph {
  position: absolute;
  top: 25px;
  width: 100%;
  height: calc(100% - 25px);
  font-size: 0.8rem;
  /*color: gray;*/
}

#article_table_content>td {
  text-align: left;
}

.pagination-sm .page-link {
  font-size: 0.6rem;
  padding: 3px 6px 3px 6px;
}

.pagination {
  margin-bottom: 4px;
  margin-top: 4px;
}

tr {
  cursor: pointer;
}

.cell-content {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

#table_foot {
  position: absolute;
  width: 100%;
  bottom: 0px;
}

</style>
