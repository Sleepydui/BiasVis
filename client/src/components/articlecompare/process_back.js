/*
 * @Author: wakouboy
 * @Date:   2022-12-25 16:14:08
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-02-18 17:23:08
 */

// require('./cola.js')

var entity_type = {}

var entity2sentence = {}



function entity2id(entity) {
  return entity.replace(/[^\w\s]/gi, '').replace(' ', '')
}




function getMiddleEntities(self) {
  let s1_para_sent_segs = self.source1_paragraphs_segments
  let s2_para_sent_segs = self.source2_paragraphs_segments

  entity2sentence = {}
  entity_type = {}
  let s1_entity_info = getEntities(self, s1_para_sent_segs, 'left')
  let s2_entity_info = getEntities(self, s2_para_sent_segs, 'right')

  // console.log(s1_entity_info, s2_entity_info)

  let entity_info = mergeEntities(self, s1_entity_info, s2_entity_info)
  console.log('entity info', entity_info)

  self.entity_info = entity_info

  calLinePosition(self, entity_info)



  let entity_array = calEntityPosition(self, entity_info)

  calEntityFontSize(self, entity_array)

  forceLayout(self, entity_array)


}

function updateMiddleText(self) {
  calLinePosition(self, self.entity_info)

  let entity_array = calEntityPosition(self, self.entity_info)

  calEntityFontSize(self, entity_array)

  forceLayout(self, entity_array)
}



function forceLayout(self, entity_array) {

  entity_array.forEach(d => {
    d.fx = self.width / 2 - self.scrollbar_width / 2 // 必须设定一个方向位置固定，不然collide的函数会出问题
  })

  const simulation = d3.forceSimulation(entity_array)
    // .force("x", d3.forceX().x(d => 0))
    .force("y", d3.forceY().y(d => {
      return d.init_y
    }).strength(0.1))
    .force("collide", d3.forceCollide(20))
    .force("charge", d3.forceManyBody().strength(5))
    .alphaMin(0.1)
    .on('end', draw)
  // .on("tick", ticked)
  // 

  function draw() {

    self.entity_g.selectAll("*").remove()
    self.line_g.selectAll("*").remove()
    self.rect_g.selectAll("*").remove()

    let color_dict = { 'GPE': '#cab2d6', 'LOC': '#cab2d6', 'PERSON': '#b2df8a' }


    let text = self.entity_g.selectAll('text')
      .data(entity_array)
      .enter()
      .append('text')
      .text(d => d['entity'])
      .attr('x', d => d.x)
      .attr('y', d => d.y)
      .attr('text-anchor', 'middle')
      .attr('alignment-baseline', 'middle')
      .attr('cursor', 'pointer')
      .attr('class', d => {
        return entity2id(d['entity'])
      })
      .attr('opacity', d => {
        if (self['entity_shown'][d['entity']]) {
          return 1
        } else {
          return self.decay_opacity
        }
      })
      .style('font-size', d => d.fontSize)
      .on('click', d => {
        // console.log(d['entity'])
        let e2s = entity2sentence[d['entity']]
        if (!self.show_all) {
          self['entity_shown'][d['entity']] = !self['entity_shown'][d['entity']]
        } else {
          self.show_all = false
          for (let e in self['entity_shown']) {
            self['entity_shown'][e] = false
          }
          self['entity_shown'][d['entity']] = true
        }

        for (let i = 0; i < e2s['left'].length; i++) {
          let p = e2s['left'][i]['p'],
            s = e2s['left'][i]['s']

          self.source1_paragraphs_segments[p]['sentences'][s]['shown'] = self['entity_shown'][d['entity']]
        }

        for (let i = 0; i < e2s['right'].length; i++) {
          let p = e2s['right'][i]['p'],
            s = e2s['right'][i]['s']

          self.source2_paragraphs_segments[p]['sentences'][s]['shown'] = self['entity_shown'][d['entity']]
        }

        self.$store.state.clickEntityOfComparisonView = Math.random()
      })



    const xMargin = 4;
    const yMargin = 2;

    self.entity_g.selectAll("text").each(function(d) {
      d.bbox = this.getBBox()
      // console.log(d.bbox)
    })


    self.rect_g
      .selectAll("rect")
      .data(entity_array)
      .join("rect")
      .attr('x', d => {
        return d.x - (d.bbox.width + 2 * xMargin) / 2
      })
      .attr('y', d => {
        return d.y - (d.bbox.height + 2 * yMargin) / 2
      })
      .attr("width", d => d.bbox.width + 2 * xMargin)
      .attr("height", d => d.bbox.height + 2 * yMargin)
      .style('fill', d => {
        return color_dict[entity_type[d['entity']]]
      })
      .attr('class', d => {
        return entity2id(d['entity'])
      })
      .attr('opacity', d => {
        if (self['entity_shown'][d['entity']]) {
          return 1
        } else {
          return self.decay_opacity
        }
      })


    for (let i = 0; i < entity_array.length; i++) {
      let sx = entity_array[i].x,
        sy = entity_array[i].y

      let info = entity_array[i]['info']

      if (info['left'] != undefined) {

        drawLine(entity_array[i]['entity'], sx, sy, info['left'])
      }

      if (info['right'] != undefined) {
        drawLine(entity_array[i]['entity'], sx, sy, info['right'])
      }
    }
  }

  const curve = d3.line().curve(d3.curveBasis)

  function drawLine(entity, sx, sy, lines) {
    for (let j = 0; j < lines.length; j++) {
      let ex = lines[j].x,
        ey = lines[j].y

      let points = [
        [sx, sy],
        [(sx + ex) / 2, sy],
        [(sx + ex) / 2, ey],
        [ex, ey]
      ]

      self.line_g.append('path')
        .attr('d', curve(points))
        .style('stroke', '#ccc')
        .style('stroke-width', 0.5)
        .style('fill', 'none')
        .attr('class', entity2id(entity))
        .attr('opacity', d => {
          if (self['entity_shown'][entity]) {
            return 1
          } else {
            return self.decay_opacity
          }

        })
    }


    function ticked() {
      text.attr('y', d => d.y)
        .attr('x', d => d.x)
      // circle.attr('cx', self.width / 2 - self.scrollbar_width / 2)
      //   .attr('cy', d => d.y)
      // .attr('cx', d => d.x)
    }

  }
}

function calEntityFontSize(self, entity_array) {
  let max_fre = d3.max(entity_array, d => {
    let left = 0
    if (d['info']['left'] != undefined) {
      left = d['info']['left'].length
    }
    let right = 0
    if (d['info']['right'] != undefined) {
      right = d['info']['right'].length
    }
    d.fre = left + right
    return left + right
  })

  let scale = d3.scaleLinear().domain([0, max_fre]).range([8, 15])

  entity_array.forEach(d => {
    d.fontSize = scale(d.fre)
  })
}



function calEntityPosition(self, entity_info) {
  // 
  let entity_array = []
  let pre = 0

  for (let e in entity_info) {
    let y = getPosition(entity_info[e])

    entity_array.push({ 'entity': e, 'init_y': y, 'info': entity_info[e] })

  }



  function getPosition(info) {
    let num = 0
    let y = 0
    if (info['left'] != undefined) {
      for (let i = 0; i < info['left'].length; i++) {
        y = y + info['left'][i]['y']
        num = num + 1
      }
    }
    if (info['right'] != undefined) {
      for (let i = 0; i < info['right'].length; i++) {
        y = y + info['right'][i]['y']
        num = num + 1
      }
    }

    y = y / num

    return y

  }



  return entity_array
}

function mergeEntities(self, s1_entity, s2_entity) {
  let entity_info = {}

  for (let e in s1_entity) {
    if (entity_info[e] == undefined) {
      entity_info[e] = {}
    }
    self['entity_shown'][e] = true
    entity_info[e]['left'] = s1_entity[e]
  }

  for (let e in s2_entity) {
    if (entity_info[e] == undefined) {
      entity_info[e] = {}
    }
    self['entity_shown'][e] = true
    entity_info[e]['right'] = s2_entity[e]
  }

  return entity_info

}

function calLinePosition(self, entity_info) {
  // $('#left_p0_s0').position().top

  for (let e in entity_info) {
    let left_info = entity_info[e]['left']

    if (left_info != undefined) {
      for (let i = 0; i < left_info.length; i++) {
        let para_index = left_info[i]['para_index'],
          sent_index = left_info[i]['sent_index'],
          index = left_info[i]['index']

        // console.log(para_index, sent_index)
        // console.log($('#left_p' + para_index + '_s' + sent_index))
        let top = $('#left_p' + para_index + '_s' + sent_index).position().top
        // let h = $('#left_p' + para_index + '_s' + sent_index).height()

        // console.log('left top', top)

        left_info[i]['x'] = self.left_article_x
        left_info[i]['y'] = top
      }
    }

    let right_info = entity_info[e]['right']

    if (right_info != undefined) {

      for (let i = 0; i < right_info.length; i++) {
        let para_index = right_info[i]['para_index'],
          sent_index = right_info[i]['sent_index'],
          index = right_info[i]['index']


        let top = $('#right_p' + para_index + '_s' + sent_index).position().top

        // console.log('right top', top)

        right_info[i]['x'] = self.right_article_x
        right_info[i]['y'] = top
      }
    }
  }

}

function getEntities(self, para_sent_segs, type) {
  let entity_info = {}

  // console.log(para_sent_segs)

  let sq = {}

  for (let i = 0; i < para_sent_segs.length; i++) {
    let p = para_sent_segs[i]
    // console.log('p', p)
    for (let j = 0; j < p['sentences'].length; j++) {
      let s = p['sentences'][j]
      // console.log('s', s)
      for (let k = 0; k < s['segments'].length; k++) {
        // 0 text, 1 type, 
        let seg = s['segments'][k]
        // console.log(seg)
        if (self.h_types.indexOf(seg[1]) >= 0) {
          if (entity_info[seg[0]] == undefined) {
            entity_info[seg[0]] = []
          }
          if (sq['p_' + i + '_s' + j] == undefined) {
            sq['p_' + i + '_s' + j] = 0
          }
          if (entity2sentence[seg[0]] == undefined) {
            entity2sentence[seg[0]] = { 'left': [], 'right': [] }
          }
          entity2sentence[seg[0]][type].push({ 'p': i, 's': j })

          entity_type[seg[0]] = seg[1]
          entity_info[seg[0]].push({ 'para_index': i, 'sent_index': j, 'index': sq['p_' + i + '_s' + j]++ })
        }
      }
    }
  }

  return entity_info
}


export {
  getMiddleEntities,
  updateMiddleText
}
