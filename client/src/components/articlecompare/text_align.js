/*
 * @Author: wakouboy
 * @Date:   2023-02-20 23:58:55
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-04-03 22:35:53
 */

// 应该，计算一数字，衡量两篇文章中有多少句子可以对齐，用来评估可比性
// 
// 
// 
var original_div_html = {}

function addSVGs(self) {

  let article_view_height = $('#compare_view').height()
  let article_head_height = $('.article_head').height()
  let article_body_height = article_view_height - article_head_height
  let width = $('#compare_view').width()
  // document.getElementById('left_article').offset;
  self.left_article_x = document.getElementById('left_article').offsetLeft + $('#left_article').width() // padng zhi 
  self.right_article_x = document.getElementById('right_article').offsetLeft - 2
  self.top_y = 10
  self.middle_width = self.right_article_x - self.left_article_x + 20

  self.center_x = (self.left_article_x + self.right_article_x) / 2
  $('#compare_view_svg').empty()
  $('#head_glyph_svg').empty()


  let svg = d3.select('#compare_view_svg').append('svg')
    .attr('width', width)
    .attr('height', article_view_height + 20)
    .attr('id', 'compare_svg')
    .append('g')
    .attr('transform', 'translate(0,' + self.top_y + ')')

  self.compare_svg = svg

  self.sentence_line_g = svg.append('g')

  self.entity_g = svg.append('g')

  self.sentence_g = svg.append('g')

  self.head_svg = d3.select('#head_glyph_svg').append('svg')
    .attr('width', $('#head_glyph_svg').width())
    .attr('height', $('#head_glyph_svg').height())
    .attr('id', 'head_svg')

  let scrollbar_width = document.getElementById('compare_view').offsetWidth - document.getElementById('compare_view').clientWidth

  let widthScale = d3.scaleLinear().domain([0, 0.4]).range([0, 6])

  // for (let i = 0; i < self.sentences1.length; i++) {
  //   let id = self.sentences1[i].id
  //   let target = self.sim_matrix[id]['max_id']
  //   let sim = self.sim_matrix[id]['max_sim']
  //   let word_num = self.sim_matrix[id]['max_word_num']

  //   let y1 = $('#' + id).position().top
  //   let x1 = self.left_article_x
  //   let y2 = $('#' + target).position().top
  //   let x2 = self.right_article_x


  //   if (word_num > 3) {
  //     svg.append('line')
  //       .datum({ 'source': id, 'target': target })
  //       .attr('class', 'align_lines')
  //       .attr('x1', x1)
  //       .attr('y1', y1)
  //       .attr('x2', x2)
  //       .attr('y2', y2)
  //       .style('stroke', '#ccc')
  //       .style('stroke-width', widthScale(sim))
  //       .on('mouseover', d => {
  //         alignSentence(self, id, target)
  //         // updateLines(self)
  //       })
  //       .on('mouseout', d => {
  //         resetOriginal()
  //       })
  //       .on('click', d => {
  //         alignSentence(self, id, target)
  //       })
  //   }
  // }

}

function drawMiddleLine(self, pairs_ids, offset, source = null, target = null, direction = null, dy = 0) {
  let svg = self.sentence_line_g

  return

  svg.selectAll('*').remove()

  let stroke_opacity = 1

  if (source != null) {
    stroke_opacity = 0.2
  }

  for (let i = 0; i < pairs_ids.length; i++) {
    let id1 = pairs_ids[i][0]
    let id2 = pairs_ids[i][1]

    if (id1 == source && id2 == target) {
      // 不画对齐的，单独画
      continue
    }
    let y1 = $('#' + id1).position().top + $('#' + id1).height() / 2
    let x1 = self.left_article_x
    let y2 = $('#' + id2).position().top + $('#' + id2).height() / 2
    let x2 = self.right_article_x


    y2 = y2 + offset

    svg.append('line')
      .datum({ 'source': id1, 'target': id2 })
      .attr('class', 'align_lines')
      .attr('x1', x1)
      .attr('y1', y1 + dy)
      .attr('x2', x2)
      .attr('y2', y2 + dy)
      .style('stroke', '#ccc')
      .style('stroke-width', 2)
      .style('stroke-opacity', stroke_opacity)
      .on('mouseover', d => {
        // alignSentence(self, d.source, d.target)
      })
      .on('mouseout', d => {
        // resetOriginal()
      })
      .on('click', d => {
        // alignSentence(self, d.source, d.target)
      })
  }

  if (source != null) {
    let id1 = source
    let id2 = target
    let y1 = $('#' + id1).position().top + $('#' + id1).height() / 2
    let x1 = self.left_article_x
    let y2 = $('#' + id2).position().top + $('#' + id2).height() / 2
    let x2 = self.right_article_x


    y2 = y2 + offset

    let y = Math.min(y1, y2)

    svg.append('line')
      .datum({ 'source': id1, 'target': id2 })
      .attr('class', 'align_lines')
      .attr('x1', x1)
      .attr('y1', y + dy)
      .attr('x2', x2)
      .attr('y2', y + dy)
      .style('stroke', '#ccc')
      .style('stroke-width', 2)
      .on('mouseover', d => {
        // alignSentence(self, d.source, d.target)
      })
      .on('mouseout', d => {
        // resetOriginal()
      })
      .on('click', d => {
        // alignSentence(self, d.source, d.target)
      })
  }

}

function drawHeadGlyph(self, pair_ids) {
  let svg = self.head_svg

  svg.selectAll('*').remove()

  let height = $('#head_glyph_svg').height()

  let left_article_x = document.getElementById('left_head').offsetLeft + $('#left_head').width() + 9
  let right_article_x = document.getElementById('right_article').offsetLeft
  let width = right_article_x - left_article_x

  let g = svg.append('g').attr('transform', 'translate(' + left_article_x + ',0)')

  let left_length = d3.sum(self.sentences1, d => d['all_words'].length)
  let right_length = d3.sum(self.sentences2, d => d['all_words'].length)

  let lengthScale = d3.scaleLinear().domain([0, Math.max(left_length, right_length)]).range([0, height])

  let bar_width = width * 0.1

  let offset_y = 0

  let id2sentence = {}

  for (let i = 0; i < self.sentences1.length; i++) {
    self.sentences1[i].y = offset_y
    self.sentences1[i].x = 0
    self.sentences1[i].height = lengthScale(self.sentences1[i].all_words.length)
    id2sentence[self.sentences1[i]['id']] = self.sentences1[i]
    offset_y += self.sentences1[i].height
  }

  offset_y = 0


  for (let i = 0; i < self.sentences2.length; i++) {
    self.sentences2[i].y = offset_y
    self.sentences2[i].x = width - bar_width
    self.sentences2[i].height = lengthScale(self.sentences2[i].all_words.length)
    id2sentence[self.sentences2[i]['id']] = self.sentences2[i]
    offset_y += self.sentences2[i].height
  }

  let left_rects = g.append('g')
    .selectAll('rect')
    .data(self.sentences1)
    .enter()
    .append('rect')
    .attr('x', d => d.x)
    .attr('y', d => d.y)
    .attr('width', bar_width)
    .attr('height', d => {
      return lengthScale(d.all_words.length)
    })
    .attr('class', 's_glyph')
    .attr('id', d => 's_glyph_' + d.id)
    .style('fill', self.source1_color)


  let right_rects = g.append('g')
    .selectAll('rect')
    .data(self.sentences2)
    .enter()
    .append('rect')
    .attr('x', d => d.x)
    .attr('y', d => d.y)
    .attr('width', bar_width)
    .attr('height', d => {
      return lengthScale(d.all_words.length)
    })
    .attr('class', 's_glyph')
    .attr('id', d => 's_glyph_' + d.id)
    .style('fill', self.source2_color)

  let line_g = g.append('g')

  // console.log('pair ids', pair_ids)
  line_g.selectAll('path')
    .data(pair_ids)
    .enter()
    .append('path')
    .attr('d', d => {
      return calPath(id2sentence[d[0]], id2sentence[d[1]])
    })
    .style('stroke', 1)
    .style('stroke', Global.lineColor)
    .style('fill', 'none')



  function calPath(p1, p2) {
    // console.log(p1, p2)
    let points = [
      [p1.x + bar_width, p1.y + p1.height / 2],
      [p2.x, p2.y + p2.height / 2]
    ]
    return 'M' + points.join('L')
  }

}

function goLense(self, oid, sentences) {
  let oindex = self.id2index[oid]
  let font_size = 14
  for (let i = 0; i < sentences.length; i++) {
    let index = sentences[i]['index']
    let id = sentences[i]['id']
    let d = Math.abs(oindex - index)
    let size = calScale(d) * font_size
    // console.log(oindex, index, d, size)
    $('#' + id).css('font-size', size)
  }

  function calScale(d) {
    // return e^(-x^2/(2*sigma^2)) 高斯函数
    // return Math.exp(-1 * d * d / (2 * 6 * 6)) * size
    if (d == 0) return 1
    if (d == 1) return 0.8
    if (d == 2) return 0.7
    if (d == 3) return 0.6
    if (d == 4) return 0.5
    if (d > 4) return 0.4
  }
}


function alignSentence(self, source, target) {


  highlightWords(self, source, target, 'left')

}


function alignSentence_back(self, source, target, direction, original_y) {

  let top1 = $('#' + source).position().top
  let top2 = $('#' + target).position().top

  // self.right_offset = top1 - top2
  let offset = original_y - top1
  // 

  // $('#' + source).css('margin-top', offset)

  if (direction == 'left') {
    $('#left_article').css('margin-top', offset)
    self.offset1 = offset
    self.offset2 = top1 - top2 + offset
    $('#right_article').css("margin-top", top1 - top2 + offset)
  }

  // console.log(top1, top2, direction)

  if (direction == 'right') {
    $('#right_article').css('margin-top', offset)
    self.offset1 = top1 - top2 + offset
    self.offset2 = offset
    $('#left_aritcle').css("margin-top", top1 - top2 + offset)
  }

  highlightWords(self, source, target, direction)

  drawMiddleLine(self, self.pair_ids, top1 - top2, source, target, direction, offset)

}


function resetOriginal(self, soruce, target) {

  $('#right_article').css("margin-top", 0)
  $('#left_article').css("margin-top", 0)

  removeUnderline(self, soruce, target)


  for (let i = 0; i < self.sentences1.length; i++) {
    let id = self.sentences1[i]['id']
    $('#' + id).css('font-size', 12.8)
  }

  for (let i = 0; i < self.sentences2.length; i++) {
    let id = self.sentences2[i]['id']
    $('#' + id).css('font-size', 12.8)
  }

  drawMiddleLine(self, self.pair_ids, 0, null, null, null)

}

function highlightWords(self, source, target, direction) {

  let wordList = []

  if (direction == 'left') {

    // wordList = self.sim_matrix[source][target]['all_sim_words']
    wordList = self.sim_matrix[source][target]['all_sim_words']

  } else {
    // wordList = self.sim_matrix[target][source]['all_sim_words']
    wordList = self.sim_matrix[target][source]['all_sim_words']

  }
  // console.log(wordList)
  hilightHtmlWords(source, wordList)
  hilightHtmlWords(target, wordList)
}

function removeUnderline(self, source, target) {

  function go(id) {
    var myDiv = document.getElementById(id)
    const underlines = myDiv.querySelectorAll('.underline');
    underlines.forEach((underline) => {
      const textNode = document.createTextNode(underline.innerText);
      underline.replaceWith(textNode)
    })
  }
  go(source)
  go(target)
}

function hilightHtmlWords(id, wordList) {


  // $('#' + id).css('color', '#888')
  // $('#' + id + ' span').css('color', 'red')


  // // 遍历所有子节点并设置颜色
  // myDiv.contents().each(function() {
  //   // 如果节点是文本节点，则将其颜色设置为你想要的颜色
  //   // console.log(this.nodeType)
  //   if (this.nodeType === 3) {
  //     $(this).css('color', 'red');
  //   } else if ($(this).is('span')) {
  //     // 如果节点是 span 元素，则保留其原来的颜色
  //   }
  // });
  // return
  var text = ''
  var myDiv = document.getElementById(id)
  if (original_div_html[id] == undefined) {
    original_div_html[id] = myDiv.innerHTML
    text = myDiv.innerHTML
  } else {
    text = original_div_html[id]
  }
  for (var i = 0; i < wordList.length; i++) {
    var word = wordList[i];

    // if (word.length < 3) {
    //   continue
    // }

    var re = new RegExp(word, 'gi')

    var matches = Array.from(new Set(text.match(re))) // 去重

    // text = text.replace(re, '<span class="underline">' + word + '</span>');

    // // Loop through the matches and wrap them in a <span> element with the underline class
    if (matches) {
      for (var j = 0; j < matches.length; j++) {
        text = text.replaceAll(matches[j], '<span class="underline">' + matches[j] + '</span>');
      }
    }

    // text = text.replace(re, '<span class="underline">' + word + '</span>');
  }
  myDiv.innerHTML = text;
}

function updateLines(self) {
  // console.log('top', self.right_offset)

  self.compare_svg.selectAll('line.align_lines')
    .attr('y2', d => {
      // console.log(d)
      let y2 = $('#' + d.target).position().top
      // console.log(y2)
      return y2 + self.right_offset
    })
}

function getTopSimSentence(self, word_num) {
  let top_sentences_ids = []
  for (let i = 0; i < self.sentences1.length; i++) {
    if (self.sim_matrix[self.sentences1[i]['id']]['max_word_num'] >= word_num) {
      let max_ids = self.sim_matrix[self.sentences1[i]['id']]['max_ids']
      for (let j = 0; j < max_ids.length; j++) {
        top_sentences_ids.push([self.sentences1[i]['id'], max_ids[j]])
      }

    }
  }
  return top_sentences_ids
}

function calSentenceSim(self, para_sentences1, para_sentences2) {
  let sentences1 = []
  let sentences2 = []

  self.id2sentence = {}

  para_sentences1.forEach(d => {
    d['sentences'].forEach(s => {
      let sent = { 'id': s['id'], 'words': s['words'], 'all_words': s['all_words'], 'sentence': s['sentence'], 'index': s['index'] }
      sentences1.push(sent)
      self.id2sentence[s['id']] = sent
    })
  })

  para_sentences2.forEach(d => {
    d['sentences'].forEach(s => {
      let sent = { 'id': s['id'], 'words': s['words'], 'all_words': s['all_words'], 'sentence': s['sentence'], 'index': s['index'] }
      sentences2.push(sent)
      self.id2sentence[s['id']] = sent
    })
  })

  self.sentences1 = sentences1
  self.sentences2 = sentences2

  let sim_matrix = {}
  // 先只考虑以左边的文章，为基准对齐，
  // 然后是，一个 合集，但是这个文章差异态度
  // 找最相似的依据JACcard距离的话，和文章graph里面的边定义不一致。。
  for (let i = 0; i < sentences1.length; i++) {
    sim_matrix[sentences1[i]['id']] = {}
    let max_sim = 0
    let max_id = ''
    let word_num = 0
    let max_ids = []
    for (let j = 0; j < sentences2.length; j++) {
      let sim_info = calSim(sentences1[i], sentences2[j])
      sim_matrix[sentences1[i]['id']][sentences2[j]['id']] = sim_info
      if (sim_info['sim'] > max_sim) { // 一个句子，与多个句子有相同的相似度, 
        max_sim = sim_info['sim']
        max_id = sentences2[j]['id']
        word_num = sim_info['sim_words'].length
        max_ids = []
        max_ids.push(sentences2[j]['id'])
      } else {
        if (sim_info['sim'] == max_sim) {
          max_ids.push(sentences2[j]['id'])
        }
      }
    }

    sim_matrix[sentences1[i]['id']]['max_sim'] = max_sim
    sim_matrix[sentences1[i]['id']]['max_ids'] = max_ids
    sim_matrix[sentences1[i]['id']]['max_word_num'] = word_num
  }

  self.sim_matrix = sim_matrix

}



function calSim(a1, a2) {
  // 一个是去掉停用词的相似度，一个是原有所有词的相似
  // 
  function calSimWords(words1, words2) {
    const set1 = new Set(words1);
    const set2 = new Set(words2);

    const intersection = new Set([...set1].filter(x => set2.has(x)));
    const union = new Set([...set1, ...set2]);

    let sim = intersection.size / union.size
    let sim_words = Array.from(intersection)

    // return { 'sim': sim, 'sim_words': sim_words } // jackard
    return { 'sim': sim_words.length, 'sim_words': sim_words } //依据词数量
  }

  let sim_info = calSimWords(a1['words'], a2['words'])
  let all_sim_info = calSimWords(a1['all_words'], a2['all_words'])
  // console.log(all_sim_info['sim_words'])
  // console.log(sim_info['sim_words'])
  // if (sim_words.length > 2) {
  //   console.log(sim_words)
  // }
  return { 'sim': sim_info['sim'], 'sim_words': sim_info['sim_words'], 'all_sim': all_sim_info['sim'], 'all_sim_words': all_sim_info['sim_words'] }
}

export {
  calSentenceSim,
  addSVGs,
  alignSentence,
  resetOriginal,
  getTopSimSentence,
  drawHeadGlyph,
  drawMiddleLine,
  goLense,
  hilightHtmlWords
}
