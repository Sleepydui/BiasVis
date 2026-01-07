/*
 * @Author: wakouboy
 * @Date:   2023-02-21 23:50:52
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-04-03 23:10:34
 */

import { getWordsFromSentence } from '../../articlecompare/text_process.js'

import { stopwords_cn, stopwords } from '../../articlecompare/stopwords.js'

var stopwords_dict = new Set(stopwords_cn.concat(stopwords))

function getSentenceWords(sentences) {
  let pp = []
  for (let sss of sentences) {
    // let gg = []
    for (let s of sss) {
      // console.log(s)
      pp.push(s.filter(d => {
        return !stopwords_dict.has(d)
      }))
    }
    // pp.push(gg)
  }
  return pp
}

function calTextSim(paragraphs1_segments, id1, paragraphs2_segments, id2) {

  let sentences1 = getSentences(paragraphs1_segments, id1)
  let sentences2 = getSentences(paragraphs2_segments, id2)


  // Global.thre_sim = 1

  // console.log(sentences1, id1)
  // console.log(sentences2, id2)
  let num = 0
  for (let i = 0; i < sentences1.length; i++) {
    for (let j = 0; j < sentences2.length; j++) {
      if (calSim(sentences1[i], sentences2[j])['sim_words'].length >= Global.thre_sim) {
        // 相似句子对
        num = num + 1
      }
    }
  }
  // console.log('num', num)
  return num
}

function calTextSim_cn(sentences1, id1, sentences2, id2) {

  // let sentences1 = getSentences(paragraphs1_segments, id1)
  // let sentences2 = getSentences(paragraphs2_segments, id2)


  let num = 0
  // Global.thre_sim = 1

  // console.log(sentences1, id1)
  // console.log(sentences2, id2)
  for (let i = 0; i < sentences1.length; i++) {
    for (let j = 0; j < sentences2.length; j++) {
      if (calSim(sentences1[i], sentences2[j])['sim_words'].length >= Global.thre_sim) {
        // 相似句子对
        num = num + 1
      }
    }
  }
  // console.log('num', num)
  return num
}


function getSentences(paragraphs_segments, id) {

  if (Global.data_name != 'debate' && Global.data_name != 'unrest') {
    let new_sentences = []
    let sss = Global.id2sentences_words[id]
    for (let ss of sss) {
      for (let s of ss) {
        new_sentences.push(s)
      }
    }
    return new_sentences
  } else {
    let sentences = []
    for (let i = 0; i < paragraphs_segments.length; i++) {
      let paragraph = paragraphs_segments[i]
      for (let j = 0; j < paragraph.length; j++) {
        // console.log(paragraph[j])

        sentences.push(getWordsFromSentence(paragraph[j]))
      }
    }
    return sentences
  }
}

function calSim(words1, words2) {
  // console.log(words1, words2)
  const set1 = new Set(words1);
  const set2 = new Set(words2);

  // console.log('==============')

  // console.log(words1.join(''))
  // console.log(words2.join(''))
  // console.log(words1)
  // console.log(words2)

  const intersection = new Set([...set1].filter(x => set2.has(x)));
  const union = new Set([...set1, ...set2]);

  let sim = intersection.size / union.size

  let sim_words = Array.from(intersection)
  // console.log(sim_words)
  // if (sim_words.length > 0) {
  //   console.log(sim_words)
  // }
  return { 'sim': sim, 'sim_words': sim_words }
}

export {
  calTextSim,
  getSentenceWords,
  calTextSim_cn
}
