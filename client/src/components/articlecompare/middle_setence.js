/*
 * @Author: wakouboy
 * @Date:   2023-03-14 14:52:24
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-04-02 20:54:47
 */

import { alignSentence } from './text_align.js'

function drawMiddleSetences(self, sentences1, sentences2, pair_ids) {
  let svg = self.sentence_g

  let a1_length = d3.sum(sentences1, d => d.sentence.length)
  let a2_length = d3.sum(sentences2, d => d.sentence.length) // 依据字符的数量

  // console.log(a1_length, a2_length)
  svg.selectAll('*').remove()

  let view_height = $('#compare_view').height() - 20
  let length_scale = d3.scaleLinear().domain([0, Math.max(a1_length, a2_length)]).range([0, view_height])
  let bar_width = self.middle_width * 0.1
  self.bar_width = bar_width

  let color = Global.topicColorScale

  let a1_g = svg.append('g')
    .attr('transform', 'translate(' + self.left_article_x + ',' + '0)')

  let top = 0

  let offset = 10

  for (let i = 0; i < sentences1.length; i++) {
    let h = length_scale(sentences1[i].sentence.length)
    sentences1[i].h = h
    sentences1[i].y = top
    sentences1[i].x = self.left_article_x + offset
    sentences1[i].w = bar_width
    a1_g.append('rect')
      .attr('x', offset)
      .attr('y', top)
      .attr('width', bar_width)
      .attr('id', 'rect' + sentences1[i]['id'])
      .attr('height', h)
      .style('stroke', 'white')
      .style('stroke-width', 0.5)
      .style('fill', () => {
        return self.sentenceColorScale(Global.sentenceType[sentences1[i]['id']])
      })
    top = top + h
  }

  let a2_g = svg.append('g')
    .attr('transform', 'translate(' + (self.right_article_x - bar_width - offset) + ',' + '0)')

  top = 0

  for (let i = 0; i < sentences2.length; i++) {
    let h = length_scale(sentences2[i].sentence.length)
    sentences2[i].h = h
    sentences2[i].y = top
    sentences2[i].x = self.right_article_x - bar_width - offset
    sentences2[i].w = bar_width
    a2_g.append('rect')
      .attr('x', 0)
      .attr('y', top)
      .attr('id', 'rect' + sentences2[i]['id'])
      .attr('width', bar_width)
      .attr('height', h)
      .style('stroke', 'white')
      .style('stroke-width', 0.5)
      .style('fill', () => {
        return self.sentenceColorScale(Global.sentenceType[sentences2[i]['id']])
      })
    top = top + h
  }

  self.side_line_g = svg.append('g')

  drawMiddleBands(self, pair_ids, 0)
}

function alignRectWithDiv(self, id) {
  let s = self.id2sentence[id]
  let my = s.y + s.h / 2
  let h = $('#' + id).height()
  $('#' + s['id']).css('top', (my - h / 2) + 'px')
  $('#' + s['id']).css({ 'display': 'block', 'pointer-events': 'auto' })
  $('#' + s['id']).css('border', '1px solid' + self.sentenceColorScale(Global.sentenceType[s['id']]))

}

function removeOverLapping(self, ids, direction) {
  // console.log('overlap', self.id2index)
  // 
  // console.log(ids)
  // ids.sort((a, b) => {
  //   return self.id2index[a] - self.id2index[b]
  // })
  // if (direction == 'right') {
  //   for (let i = 0; i < ids.length; i++) {
  //     console.log('i', self.id2index[ids[i]])
  //   }
  // }

  let top = 0

  for (let i = 0; i < ids.length; i++) {
    let tt = $('#' + ids[i]).position().top
    // if (direction == 'right') {
    //   console.log('top', tt)
    //   console.log('pre', top)
    // }
    if (tt < top) {
      $('#' + ids[i]).css('top', top + 'px')
      self.id_div_y[ids[i]] = top
    } else {
      tt = top
      self.id_div_y[ids[i]] = tt
      $('#' + ids[i]).css('top', top + 'px')
    }
    top = Math.max(tt, top) + $('#' + ids[i]).height() + 20
  }
}

function alignAllRectsWithDiv(self, left_ids, right_ids) {
  self.id_div_y = {}
  $('div.sentence').css({ 'display': 'none', 'pointer-events': 'none' })
  for (let i = 0; i < left_ids.length; i++) {
    alignRectWithDiv(self, left_ids[i])
  }
  for (let i = 0; i < right_ids.length; i++) {
    alignRectWithDiv(self, right_ids[i])
  }
  removeOverLapping(self, left_ids, 'left')
  removeOverLapping(self, right_ids, 'right')

  self.side_line_g.selectAll('*').remove()

  addLeftSentenceRectLine(self, left_ids)

  addRightSentenceRectLine(self, right_ids)
}

function addLeftSentenceRectLine(self, ids) {
  let svg = self.sentence_g.append('g')

  for (let i = 0; i < ids.length; i++) {
    let id = ids[i]
    let y1 = $('#' + id).position().top + $('#' + id).height() / 2
    let x1 = self.left_article_x - 2
    let x2 = self.id2sentence[id].x
    let y2 = self.id2sentence[id].y + self.id2sentence[id].h / 2

    svg.append('line')
      .attr('x1', x1)
      .attr('y1', y1)
      .attr('x2', x2)
      .attr('y2', y2)
      .style('fill', 'none')
      .style('stroke', '#ccc')
      .style('stroke-width', 1)
  }

}

function addRightSentenceRectLine(self, ids) {
  let svg = self.sentence_g.append('g')

  for (let i = 0; i < ids.length; i++) {
    let id = ids[i]
    let x1 = self.id2sentence[id].x + self.bar_width
    let y1 = self.id2sentence[id].y + self.id2sentence[id].h / 2
    let y2 = $('#' + id).position().top + $('#' + id).height() / 2
    let x2 = self.right_article_x

    svg.append('line')
      .attr('x1', x1)
      .attr('y1', y1)
      .attr('x2', x2)
      .attr('y2', y2)
      .style('fill', 'none')
      .style('stroke', '#ccc')
      .style('stroke-width', 1)
  }

}

function drawMiddleBands(self, pair_ids, offset) {
  let svg = self.sentence_line_g
  const curve = d3.line().curve(d3.curveBasis)
  svg.selectAll('*').remove()

  for (let i = 0; i < pair_ids.length; i++) {
    let id1 = pair_ids[i][0]
    let id2 = pair_ids[i][1]
    let s1 = self.id2sentence[id1]
    let s2 = self.id2sentence[id2]

    svg.append('path')
      .datum({ 'left': id1, 'right': id2 })
      .attr('class', 'align_lines')
      .attr('d', getPath(s1, s2))
      .style('stroke-width', 2)
      // .style('stroke', '#ccc')
      .style('fill', '#ccc')
      .style('opacity', 0.6)
      .on('mouseover', function(d) {
        // $('#' + d.left).css('border', '1px solid red')
        // $('#' + d.right).css('border', '1px solid red')
        alignSentence(self, d.left, d.right)
        let color = self.sentenceColorScale(Global.sentenceType[id1])
        $('#' + d.left + ' ' + 'span.underline').css('background-color', color)
        $('#' + d.right + ' ' + 'span.underline').css('background-color', color)
        d3.selectAll('.align_lines').style('opacity', 0.2)
        d3.select(this).style('opacity', 1)

      })
      .on('mouseout', d => {
        // resetOriginal()
        // $('div.sentence').css('border', '0.5px solid #eee')
        // 
        d3.selectAll('.align_lines').style('opacity', 0.6)
        $('span.underline').css('background-color', 'white')
      })
      .on('click', d => {
        // alignSentence(self, d.source, d.target)
      })
  }



  function getPath(s1, s2) {
    let p1 = [s1.x + s1.w, s1.y]
    let p2 = [s2.x, s2.y]
    let p3 = [s2.x, s2.y + s2.h]
    let p4 = [s1.x + s1.w, s1.y + s1.h]

    let path1 = 'M' + [p1, p2].join('L')
    // let path1 = curve([p1, [p1[0] + (p2[0] - p1[0]) / 2, p1[1]],
    //   [p1[0] + (p2[0] - p1[0]) / 2, p2[1]], p2
    // ])
    let path2 = 'L' + [p2, p3].join("L")

    let path3 = 'L' + [p3, p4].join("L")

    // let path3 = curve([p3, [p3[0] - (p3[0] - p4[0]) / 2, p3[1]],
    //   [p3[0] - (p3[0] - p4[0]) / 2, p4[1]], p4
    // ])
    let path4 = 'L' + [p4, p1].join("L")
    // console.log(path1, path2, path3, path4)
    return path1 + path2 + path3 + path4
    // return path1
  }
}


export {
  drawMiddleSetences,
  alignRectWithDiv,
  alignAllRectsWithDiv
}
