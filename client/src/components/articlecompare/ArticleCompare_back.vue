<template>
  <div id="articlecompare">
    <div id="a-left">
      <div id="a-left-entity">
      </div>
      <div id="a-left-article" class="article">
      </div>
    </div>
    <div id="a-middle">
      <div id="a-middle-panel">
        <div class="sim_header" style="font-size:0.9rem">
          Article similarity: {{similarity}}
        </div>
        <div class="slidecontainer">
          Matching threshold: {{matching_threshold}}
          <input type="range" class="slider"  min="0" max="100" value="85" id="matching_threshold">        
        </div>        
        <div style="display: flex;align-items: center;">
          <span style="margin-right:5px"> Alignment: </span>
          <label class="switch" >
            <input type="checkbox" style="margin-left:10px; padding-left:10px">
            <span class="switch_slider"></span>
          </label>
        </div>
      </div>
      <div id="a-middle-article" class="article">
        <svg></svg>
      </div>
    </div>

    <div id="a-right">
      <div id="a-right-entity">
      </div>
      <div id="a-right-article" class="article">
      </div>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';
export default {
  name: 'ArticleCompare',
  data() {
    return {
      matching_threshold: 0.85,
      similarity: null
    }
  },

  computed: {
    ...mapGetters(['getTwoNewsMeida']),
  },

  mounted: function() {
    let self = this;
    // this.go()
    if (Global.alldata != undefined) {
      // this.drawOverview()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      // this.drawOverview()
      let self = this;
      self.draw();
    }
  },
  methods: {
    scroll: function(pos, deltaY) {
      let self = this;
      if (pos == 'left') {
        let top = self.left_scroll_top + deltaY;
        if (top < 0)
          top = 0;
        else if (top > self.left_scroll_height)
          top = self.left_scroll_height
        self.left_scroll_top = top;
      }
      else {
        let top = self.right_scroll_top + deltaY;
        if (top < 0)
          top = 0;
        else if (top > self.right_scroll_height)
          top = self.right_scroll_height
        self.right_scroll_top = top;
      }
      console.log('scroll', pos)
      self.update_center_paragraph(pos, deltaY);
      self.draw_links();
    },
    go: function() {
      let Url = 'compareTwoArticles'
      let paramsObj = { 'article_ids': '' }
      console.time('compare articles')
      CommunicateWithServer('get', paramsObj, Url, data => {
        console.log(data)
        console.timeEnd('compare articles')
        // self.process()
      })
    },
    draw_panel: function() {
      let self = this;

      let slider = document.getElementById("matching_threshold");
      slider.oninput = function() {
        self.matching_threshold = (this.value/100.0).toFixed(2);
        self.draw_links();
      }

    },
    force_scroll: function(pos, delta) {
      let self = this;
      let prev_scroll_top, scrollTop;
      if (pos == 'right') {
        prev_scroll_top = self.right_scroll_top
        scrollTop = prev_scroll_top+delta;
        if (scrollTop < 0)
          scrollTop = 0
        else if (scrollTop > self.right_scroll_height)
          scrollTop = self.right_scroll_height;

        self.right_scroll_top = scrollTop;        
      } else {
        prev_scroll_top = self.left_scroll_top
        scrollTop = prev_scroll_top+delta;
        if (scrollTop < 0)
          scrollTop = 0
        else if (scrollTop > self.left_scroll_height)
          scrollTop = self.left_scroll_height;

        self.left_scroll_top = scrollTop;   
      }

      delta = scrollTop - prev_scroll_top;
      let steps = 30;
      for (let i = 0; i < steps; i += 1) {
        setTimeout(function() {
          document.getElementById('a-' + pos + '-article').scrollTop = prev_scroll_top + (i+1) * delta/steps;
        }, 15*i)
      }
    },
    alignment: function(pos) {
      let self = this;
      let left_scroll_top = self.left_scroll_top;
      let right_scroll_top = self.right_scroll_top;      


      if (pos == 'left') {
        let index = self.left_center_paragraph.index;
        let array = self.sim_matrix[index]

        let max_sim = 0
        let match = -1
        for (let j = 0; j < self.lb; j++) {
          let sim = array[j];
          if (sim > self.matching_threshold && sim > max_sim) {
            max_sim = sim;
            match = j;
          }
        }

        if (match == -1)
          return;
        let div = self.left_center_paragraph.div;
        let target_height = div.node().offsetTop - left_scroll_top;

        let right_div = d3.select('#a-right-article')         
          .selectAll('div')
          .filter((d,i) => i == match)

        let prev_right_div = self.right_center_paragraph.div
        if (prev_right_div != null)
          prev_right_div.classed('highlight', false)
        right_div.classed('highlight', true)
        self.right_center_paragraph.div = right_div
        let source_height = right_div.node().offsetTop - right_scroll_top;

        self.force_scroll('right', source_height-target_height);
      } else {
        let index = self.right_center_paragraph.index;
        let max_sim = 0
        let match = -1
        for (let i = 0; i < self.la; i++) {
          let sim = self.sim_matrix[i][index];
          if (sim > self.matching_threshold && sim > max_sim) {
            max_sim = sim;
            match = i;
          }
        }

        if (match == -1)
          return;
        let div = self.right_center_paragraph.div;

        let target_height = div.node().offsetTop - right_scroll_top;

        let left_div = d3.select('#a-left-article')         
          .selectAll('div')
          .filter((d,i) => i == match)

        let prev_left_div = self.left_center_paragraph.div
        if (prev_left_div != null)
          prev_left_div.classed('highlight', false)
        left_div.classed('highlight', true)
        self.left_center_paragraph.div = left_div
        let source_height = left_div.node().offsetTop - left_scroll_top;

        self.force_scroll('left', source_height-target_height);
      }
    },
    update_center_paragraph: function(pos,deltaY) {
      let self = this;
      let center_pos = parseInt(d3.select('#a-' + pos + '-article')
        .node().offsetHeight)/2

      let scroll_top = 0;
      if (pos == 'left') {
        scroll_top = self.left_scroll_top;
      } else {
        scroll_top = self.right_scroll_top;
      }

      let index = -1;
      let div = d3.select('#a-' + pos + '-article')
        .selectAll('div')
        .filter(function(d, i) {
            let div = d3.select(this);
            // console.log('div', div)
            let top = parseInt(div.node().offsetTop - scroll_top)
            let down = top + parseInt(div.node().offsetHeight);

            // console.log('i', i, 'top', top, 'down', down, 'center_pos', center_pos)
            if (center_pos >= top && center_pos < down) {
              index = i
              // console.log(index)
              return true;
            } else {
              return false;
            }
          })

      if (index != -1) {
        if (pos == 'left') {
          let prev_index = self.left_center_paragraph.index
          let prev_div = self.left_center_paragraph.div
          if (prev_div != null)
            prev_div.classed('highlight', false)
          div.classed('highlight', true)
          self.left_center_paragraph = {'index': index, 'div': div};
          // console.log('left_center_paragraph', self.left_center_paragraph)
          if (index!=prev_index) {
            self.alignment(pos)
          }
        } else {
          let prev_index = self.right_center_paragraph.index
          let prev_div = self.right_center_paragraph.div
          if (prev_div != null)
            prev_div.classed('highlight', false)
          div.classed('highlight', true)
          self.right_center_paragraph = {'index': index, 'div': div};
          // console.log('left_center_paragraph', self.left_center_paragraph)
          if (index!=prev_index) {
            self.alignment(pos)
          }
        }
      }
    },
    draw: function() {
      let self = this;
      self.scaleRatio = self.getRatio();
      self.left_scroll_top = 0;
      self.right_scroll_top = 0;

      let article_ids = [738,2005];
      console.log(Global.matrix)
      let similarity = Global.matrix[article_ids[0]][article_ids[1]];
      let articles = [];
      let articles_all = Global.alldata[0]['articles'].concat(Global.alldata[1]['articles'])
      article_ids.forEach(id => {
        articles.push(articles_all[id])
      })
      console.log(articles)      
      self.articles = articles;
      self.similarity = similarity.toFixed(2);
      console.log(similarity)      

      for (let i in articles) {
        let content = articles[i].content;
        let paragraphs = content.split('\n\n')
        articles[i]['paragraphs'] = paragraphs;        
      }

      let Url = 'getTwoArticles'
      let paramsObj = {'dataset': 'debate', 'article_ids': article_ids, 'a':articles[0]['paragraphs'], 'b': articles[1]['paragraphs']}
      CommunicateWithServer('get', paramsObj, Url, data => {
        
        let sim_matrix = data['matrix'];
        self.sim_matrix = sim_matrix;
        console.log('sim_matrix', sim_matrix)

        let middle = d3.select('#a-middle-article')
        let width = middle.style("width").slice(0, -2)
        let height = middle.style("height").slice(0, -2) 
        let svg = middle.select('svg')
            .attr('width', width)
            .attr('height', height)

        self.width = width;
        self.height = height;
        self.left_center_paragraph = {'index': -1, 'div': null}
        self.right_center_paragraph = {'index': -1, 'div': null}

        self.draw_panel()
        self.draw_single_article(articles[0], 'left')
        self.draw_single_article(articles[1], 'right')

        self.left_scroll_height = d3.select('#a-left-article')
          .node().scrollHeight /self.scaleRatio;
        self.right_scroll_height = d3.select('#a-right-article')
          .node().scrollHeight /self.scaleRatio;

        self.draw_links()
        self.update_center_paragraph('left', 0);
        self.update_center_paragraph('right', 0);
        
      })
    },
    draw_path: function(left_top, left_down, right_top, right_down) {
      let self = this;
      let padding = 5;
      let points = [[padding, left_top], [padding, left_down], [self.width-padding, right_down], [self.width-padding, right_top]]
      let path = d3.path();
      path.moveTo(points[0][0], points[0][1])
      points.slice(1).forEach(point => {
        path.lineTo(point[0], point[1])
      })
      path.closePath();

      return path.toString();
    },
    draw_link: function(i, j, sim) {
      let self = this;
      let left_scroll_top = d3.select('#a-left-article')
        .node().scrollTop
      let left = d3.select('#a-left-article')
        .selectAll('div')
        .filter((d, ii) => ii == i)
      let left_height = left.node().offsetTop - left_scroll_top + parseInt(left.style("height").slice(0, -2))/2+10
      let left_top = left.node().offsetTop - left_scroll_top;
      let left_down = left.node().offsetTop - left_scroll_top + parseInt(left.style("height").slice(0, -2))+10;


      let right = d3.select('#a-right-article')
        .selectAll('div')
        .filter((d, ii) => ii == j)
      let right_scroll_top = d3.select('#a-right-article')
        .node().scrollTop
      let right_height = right.node().offsetTop - right_scroll_top  + parseInt(right.style("height").slice(0, -2))/2+10
      let right_top = right.node().offsetTop - right_scroll_top;
      let right_down = right.node().offsetTop - right_scroll_top + parseInt(right.style("height").slice(0, -2))+10;


      let svg = d3.select('#a-middle-article')
        .select('svg')

      svg.append('path')
        .datum(sim.toFixed(2))
        .attr('class', 'link')
        .attr('d', self.draw_path(left_top, left_down, right_top, right_down))
        .append('title')
        .text(d => d)
    },
    draw_links: function() {
      let self = this;

      d3.select('#a-middle-article')
        .select('svg')
        .selectAll('.link')
        .remove()

      let articles = self.articles;
      let a = articles[0]['paragraphs'];
      let b = articles[1]['paragraphs'];
      let sim_matrix = self.sim_matrix;
      let la = a.length;
      let lb = b.length;
      self.la = la;
      self.lb = lb;

      for (let i = 0; i < la; i++)
        for (let j = 0; j < lb; j++) {
          let sim = sim_matrix[i][j]
          if (sim > self.matching_threshold) {
            self.draw_link(i, j, sim);
          }
        }
    },
    match_entity: function(words, entity) {
      let self = this;
      let entity_words = entity.split(' ').map(d => self.remove_punctuation(d));
      let el = entity_words.length
      let wl = words.length
      let output = []

      for (let i = 0; i < wl;i++) {
        while (words[i] != entity_words[0] && i < wl) {
          i++;
        }
        let j = 1;
        while (j < el) {
          if (words[i+j] != entity_words[j]) {
            break
          } else {
            j += 1;
          }
        }
        if (j == el) {
          for (let j = 0; j < el;j++) 
            output.push(i+j)
        }
      }
      return output;
    
    },
    remove_punctuation: function(text) {
      return text.replace(/[\ |\~|\`|\!|\@|\#|\$|\%|\^|\&|\*|\(|\)|\-|\_|\+|\=|\||\\|\[|\]|\{|\}|\;|\:|\"|\'|\,|\<|\.|\>|\/|\?]/g,"")
    },
    draw_single_article: function(article, pos) {
      let self = this;

      // meta info
      let meta = d3.select('#a-' + pos + '-entity')
        
      let source = meta.append('div')
        .attr('class', 'source_header')
        .html('Source: ')
      source.append('span')
        .attr('class', 'source')
        .html(article.source)

      let title = meta.append('div')
        .attr('class', 'title_header')
        .html('Title: ')
      title.append('a')
        .attr('class', 'title')
        .attr('href', article.url)
        .attr('target', '_blank')
        .html(article.title)

      let published = meta.append('div')
        .attr('class', 'published_header')
        .html('Published: ')
      published.append('span')
        .attr('class', 'published')
        .html(article.published)

      let entity_list = article.entities;
      let entity_type = {};
      for (let i = 0; i < entity_list.length; i++) {
        let d = entity_list[i];
        let e, t;
        [e,t] = d
        if (e == 'trump') {
          t = 'PERSON';
          entity_list[i][1] = t;
        }
        entity_type[e] = t;
      }

      // console.log('entity_type',entity_type)
      let color = d3.scaleOrdinal()
        .domain(['PERSON', 'NORP', 'ORG', 'GPE', 'LOC'])
        .range(['green','green','orange','blue','blue'])
      let entities = meta.append('div')
        .attr('class', 'entity_header')
        .html('Entities:')
      entities.selectAll('span')
        .data(entity_list)
        .enter().append('span')
        .attr('class', d=> {
          return d[0].replace(' ', '-');
        })
        .style('color', d => color(d[1]))
        .classed('entity', true)
        .html(d => d[0] + '  ')  

      // paragraphs
      d3.select('#a-' + pos + '-article')
        .on('wheel.zoom', (e, d, i) => {
          let deltaY = parseInt(d3.event.deltaY / self.scaleRatio);
          self.scroll(pos, deltaY)
        })
        .on('scroll', (e, i) => {
          self.draw_links();
        })

      let paragraphs = d3.select('#a-' + pos + '-article')
        .selectAll('div')
        .data(article.paragraphs)
        .enter().append('div')
        .attr('class', 'paragraph')

      paragraphs.each(function(d, i) {
        let words = d.split(' ');
        let classes = {};
        let type = {};
        let cleaned_words = words.map(d => self.remove_punctuation(d.toLowerCase()))
        entity_list.forEach(d => {
          let [e, t] = d;
          let index = [];
          index = self.match_entity(cleaned_words, e);
          e = e.replace(' ', '-')
          index.forEach(i => {
            classes[i] = e
            type[i] = t
          })
        })

        d3.select(this)
          .selectAll('span')
          .data(words)
          .enter().append('span')
          .attr('class', (d, i) => {
            if (i in classes)
              return classes[i];
            else
              return null;
          })
          // .classed(d => d, true)
          .classed('word', true)
          .style('color', (d, i) => {
            if (i in type) {
              return color(type[i]);
            } else{
              return 'none';
            }
          })
          .html(d => d + ' ')  
      })
    },
    //获取屏幕缩放比例
    getRatio: function() {
      let ratio=0;
      let screen=window.screen;
      let ua=navigator.userAgent.toLowerCase();

      if(window.devicePixelRatio !== undefined)
      {
          ratio=window.devicePixelRatio;    
      }
      else if(~ua.indexOf('msie'))
      {
          if(screen.deviceXDPI && screen.logicalXDPI)
          {
              ratio=screen.deviceXDPI/screen.logicalXDPI;        
          }
      
      }
      else if(window.outerWidth !== undefined && window.innerWidth !== undefined)
      {
          ratio=window.outerWidth/window.innerWidth;
      }
      return ratio;
    }
  }
}

</script>
<style>
#articlecompare {
  background-color: red;
}

#a-left {
  position: absolute;
  width: 40%;
  height: 100%;
  /* background-color: red; */
}

#a-left-entity {
  position: absolute;
  width: 100%;
  height: 23%;
  /* background-color: red; */
  text-align: left;
  font-size: 0.9rem;
  border: 1px solid #ccc;
  border-radius: 5px;
}

#a-left-entity div {
  margin-left: 15px;
  margin-right: 5px;
  margin-top: 5px;

}

#a-left-article {
  position: absolute;
  top: 23%;
  width: 100%;
  height: 77%;
  /* background-color: blue; */
  overflow: auto;
  border: 1px solid #ccc;
  border-radius: 5px;
  text-align: right;

}

#a-middle {
  position: absolute;
  left: 40%;
  width: 20%;
  height: 100%;
  /* background-color: green; */
}

#a-middle-panel {
  position: absolute;
  width: 100%;
  height: 23%;
  text-align: left;
  /* background-color: red; */
  font-size: 0.9rem;
}

#a-middle-panel div {
  margin-left: 15px;
  margin-right: 5px;
  margin-top: 20px;
}

#a-middle-article {
  position: absolute;
  top: 23%;
  width: 100%;
  height: 77%;
}

#a-right {
  position: absolute;
  left: 60%;
  width: calc(40% - 5px);
  height: 100%;
  border: 1px solid #ccc;
  /* background-color: blue; */
}

#a-right-entity {
  position: absolute;
  width: 100%;
  height: 23%;
  text-align: left;
  /* background-color: red; */
  font-size: 0.9rem;
  border: 1px solid #ccc;
  border-radius: 5px;
  overflow: hidden;
}

#a-right-entity div {
  margin-left: 15px;
  margin-right: 5px;
  margin-top: 5px;
}

#a-right-article {
  position: absolute;
  top: 23%;
  width: 100%;
  height: 77%;
  /* background-color: blue; */
  overflow: auto;
  text-align: left;
}

.paragraph {
  width: auto;
  height: auto;
  border: 1px solid #ccc;
  border-radius: 5px;
  padding: 4px;
  padding-left: 5px;
  padding-right: 5px;
  margin: 2px;
  margin-left: 5px;
  margin-right: 5px;
}
.highlight {
  border: 3px solid #ccc;
  margin-top: 20px;
  margin-bottom: 20px;
}

.word {
  font-size: 0.9rem;
}

.sim {
  font-size: 0.9rem;
}

.source {
  font-size: 0.9rem;
}
.title {
  font-size: 0.9rem;
}
.published {
  font-size: 0.9rem;
}

.entity {
  /* padding: 1px; */
  margin: 5px;
  font-size: 0.8rem;
  border: 1px solid #eee;
  border-radius: 3px;
}

.article::-webkit-scrollbar{
  width:5px;
  height:10px;
}
.article::-webkit-scrollbar-track{
  background: rgb(239, 239, 239);
  border-radius:2px;
}
.article::-webkit-scrollbar-thumb{
  background: #bfbfbf;
  border-radius:10px;
}
.article::-webkit-scrollbar-thumb:hover{
  background: #333;
}
.article::-webkit-scrollbar-corner{
  background: #179a16;
} 

/* .link {
  stroke: #ccc;
  stroke-width: 5px;
  stroke-opacity: 0.7;
  stroke-linecap: round;
} */
.link {
  fill: #ccc;
  stroke: none;
  fill-opacity: 0.7;
}

.slider {
  -webkit-appearance: none;
  width: 85%; 
  height: 10px;
  background: #d3d3d3;
  outline: none;
  opacity: 0.7;
  -webkit-transition: .2s;
  transition: opacity .2s;
}

.slider:hover {
  opacity: 1;
}

.slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 10px;
  height: 10px;
  background: #04AA6D;
  cursor: pointer;
}

.slider::-moz-range-thumb {
  width: 10px;
  height: 10px;
  background: #04AA6D;
  cursor: pointer;
}


.switch {
  position: relative;
  display: inline-block;
  width: 22px;
  height: 12px;
}

/* Hide default HTML checkbox */
.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

/* The slider */
.switch_slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  -webkit-transition: .4s;
  transition: .4s;
}

.switch_slider:before {
  position: absolute;
  content: "";
  height: 10px;
  width: 10px;
  left: 1px;
  bottom: 1px;
  background-color: white;
  -webkit-transition: .4s;
  transition: .4s;
}

input:checked + .switch_slider {
  background-color: rgb(80,196,153);
}

input:focus + .switch_slider {
  box-shadow: 0 0 1px rgb(80,196,153);
}

input:checked + .switch_slider:before {
  -webkit-transform: translateX(10px);
  -ms-transform: translateX(10px);
  transform: translateX(10px);
}


</style>
