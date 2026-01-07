var boundingBox = []

function addMiddleKeywords(self, sentences1, sentences2) {

  console.log(sentences1)
  let top_words = getMiddleWords(self, sentences1, sentences2)
  console.log(top_words)

  calWordsInitPosition(self, top_words, sentences1, sentences2)
  let fontSizeScale = d3.scaleLinear().domain(d3.extent(top_words, d => d['num1'] + d['num2'])).range([10, 20])

  top_words.forEach(d => {
    d.size = fontSizeScale(d['num1'] + d['num2'])
  })

  self.entity_g.selectAll('*').remove()

  let line_g = self.entity_g.append('g')
  let text_g = self.entity_g.append('g')

  let width = self.middle_width
  let dw = 0.2 * width

  let diff_max = d3.max(top_words, d => Math.abs(d.num1 - d.num2))

  let offsetScale = d3.scaleLinear().domain([-1 * diff_max, diff_max]).range([-1 * dw, dw])

  top_words.forEach(d => {
    d.x = d.x - offsetScale(d.num1 - d.num2)
  })

  calFinalPosition(self, top_words)

  text_g.selectAll('text')
    .data(top_words)
    .enter()
    .append('text')
    .attr('y', d => d.y)
    .attr('x', d => {
      return d.x
    })
    .text(d => d.word)
    .attr('text-anchor', 'middle')
    .attr('alignment-baseline', 'middle')
    .style('font-size', d => d.size)

  let lines = []

  for (let word of top_words) {
    for (let link of word['left_links']) {
      lines.push([
        [self.left_article_x, link.y],
        [word.x, word.y],
        word,
        link.id
      ])
    }
    for (let link of word['right_links']) {
      lines.push([
        [word.x, word.y],
        [self.right_article_x, link.y],
        word,
        link.id
      ])
    }
  }


  var curve = d3.line().curve(d3.curveBasis)

  line_g.selectAll('path')
    .data(lines)
    .enter()
    .append('path')
    .attr('d', d => {
      // let points = [d[0], d[1]]
      let x = (d[0][0] + d[1][0]) / 2
      let points = [d[0],
        [x, d[0][1]],
        [x, d[1][1]],
        d[1]
      ]
      return curve(points)
    })
    .style('fill', 'none')
    .style('stroke', '#eee')
    .style('stroke-width', 0.5)


}


function calFinalPosition(self, top_words) {
  boundingBox = []

  let dy = 1 // 每一次抖动的距离


  for (let i = 0; i < top_words.length; i++) {
    let tick = 0
    let word = top_words[i]
    let init_y = word.y
    let my = 0
    while (1) {

      word.y = init_y + tick * dy
      if (textCollide(self, word, boundingBox)) {
        word.y = init_y - tick * dy
        if (!textCollide(self, word, boundingBox)) {
          word.placed = true
        }
      } else {
        word.placed = true
        break
      }

      if (tick++ > 1000) {
        word.placed = false
        break
      }
    }
  }


}



function calWordsInitPosition(self, words, sentences1, sentences2) {

  function goPos(word, sentences1, sentences2) {
    let num1 = 0
    let num2 = 0
    let y1 = 0
    let y2 = 0

    word['left_links'] = []
    word['right_links'] = []
    sentences1.forEach(d => {
      if (d.words.indexOf(word['word']) >= 0) {
        num1 = num1 + 1
        let ly = $('#' + d.id).position().top + $('#' + d.id).height() / 2 + self.offset1
        y1 = y1 + ly
        word['left_links'].push({ 'id': d.id, 'y': ly })
      }
    })

    sentences2.forEach(d => {
      if (d.words.indexOf(word['word']) >= 0) {
        num2 = num2 + 1
        let ry = $('#' + d.id).position().top + $('#' + d.id).height() / 2 + self.offset2
        word['right_links'].push({ 'id': d.id, 'y': ry })
        y2 = y2 + ry
      }
    })
    word['y'] = (y1 + y2) / (num1 + num2)
  }

  for (let word of words) {
    goPos(word, sentences1, sentences2)
    word['x'] = self.center_x
  }
}

function getMiddleWords(self, sentences1, sentences2) {

  function goWords(sentences) {
    let words = []
    sentences.forEach(s => {
      words = words.concat(s['words'])
    })
    return words
  }

  function goDict(words, word_dict, index) {
    for (let word of words) {
      if (word_dict[word] == undefined) {
        word_dict[word] = [0, 0]
      }
      word_dict[word][index]++
    }
  }
  let words1 = goWords(sentences1)
  let words2 = goWords(sentences2)

  let word_dict = {}

  goDict(words1, word_dict, 0)
  goDict(words2, word_dict, 1)

  let top_words = Object.keys(word_dict).map(d => {
    return { 'word': d, 'num1': word_dict[d][0], 'num2': word_dict[d][1] }
  }).filter(d => d.word.length > 2)

  top_words.sort((a, b) => {
    return (b.num1 + b.num2) - (a.num1 + a.num2)
  })


  return top_words.slice(0, 30)

}

function textCollide(self, d, boundingBox) {
  let rem = 15
  let wordCanvas = Global.wordCanvas
  let wordCtx = wordCanvas.getContext("2d")
  wordCtx.textAlign = "center"
  wordCtx.textBaseline = "middle"

  wordCtx.font = (d.size + rem * 0.15).toString() + "px Helvetica";

  // console.log(wordCtx.measureText(d.word))

  let w = Math.ceil(wordCtx.measureText(d.word).width)
  let h = Math.ceil(d.size + rem * 0.15);
  let x = d.x;
  let y = d.y;
  let stx = parseInt(Math.floor(x - w * 0.5));
  let enx = parseInt(Math.ceil(x + w * 0.5));
  let sty = parseInt(Math.floor(y - h * 0.5));
  let eny = parseInt(Math.ceil(y + h * 0.5));
  d.stx = stx
  d.sty = y
  d.h = h

  for (let i = 0; i < boundingBox.length; i++) {
    let bbox = boundingBox[i];
    if (
      Math.max(bbox.stx, stx) < Math.min(bbox.enx, enx) &&
      Math.max(bbox.sty, sty) < Math.min(bbox.eny, eny)
    )
      return true
  }
  boundingBox.push({ stx: stx, enx: enx, sty: sty, eny: eny })
  return false
}



export {
  addMiddleKeywords
}
