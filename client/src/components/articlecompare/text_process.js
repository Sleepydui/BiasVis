/*
 * @Author: wakouboy
 * @Date:   2023-02-18 17:22:42
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-04-02 20:36:53
 */
import { stopwords } from './stopwords.js'
import { stopwords_cn } from './stopwords.js'

var stopwords_cn_dict = new Set(stopwords_cn)
var stopwords_dict = new Set(stopwords)


function calculateSimilarity(text1, text2) {
  // 移除标点符号
  text1 = text1.replace(/[^\w\s]/g, "").toLowerCase();
  text2 = text2.replace(/[^\w\s]/g, "").toLowerCase();

  // 将文本拆分成单词
  let words1 = text1.split(/\s+/);
  let words2 = text2.split(/\s+/);

  // 计算单词交集和并集
  let intersection = words1.filter(word => words2.includes(word));
  let union = [...new Set([...words1, ...words2])];

  // 计算相似度
  let similarity = intersection.length / union.length;

  return similarity;
}


function splitSentence(id, sentence, keywords_info) {
  // console.log(sentence)

  let words = keywords_info['words']
  let word_type = keywords_info['word_type']

  let text_html = highlightWordsAndNames(sentence, words, word_type)

  return text_html
  // return getWordsFromSentence(sentence).join(' ')

}

function getKeywordsFromSentence(words) {

  if (Global.data_name != 'debate' && Global.data_name != 'unrest') {
    let clean_words = words.filter(d => {
      return !stopwords_cn_dict.has(d)
    })
    return clean_words
  } else {
    let clean_words = words.filter(d => {
      return stopwords.indexOf(d) < 0
    })
    return clean_words
  }
}

function getWordsFromSentence(sentence) {
  let words = []
  if (Global.data_name != 'debate' && Global.data_name != 'unrest') {
    words = sentence.filter(d => {
      return !stopwords_cn_dict.has(d)
    })

  } else {

    words = sentence.match(/\b\w+\b/gi)

    if (words == null) {
      return []
    }

    words = words.map(word => word.toLowerCase());

    words = words.filter(d => {
      return stopwords.indexOf(d) < 0
    })
  }

  return words
}

function getAllWordsFromSentence(sentence) {

  let words = []
  if (Global.data_name != 'debate' && Global.data_name != 'unrest') {

  } else {
    words = sentence.match(/\b\w+\b/gi)

    if (words == null) {
      return []
    }

    words = words.map(word => word.toLowerCase())
  }

  // words = words.filter(d => {
  //   return d.length > 2
  //   // return stopwords.indexOf(d) < 0
  // })

  return words
}


function highlightWordsAndNames(text, keywords, word_type) {
  // 构建正则表达式，匹配单词和标点符号
  let pattern = /[\w']+|[^\w\s]/g;

  // 按单词和标点符号进行切分，并构建 HTML 标签
  let html = text.replace(pattern, match => {
    // 判断当前匹配的单词或人名是否在数组中
    let isMatch = keywords.some(keyword => {
      // 判断是否是人名
      if (keyword.includes(" ")) {
        return match.toLowerCase() === keyword.toLowerCase().split(" ")[0] ||
          match.toLowerCase() === keyword.toLowerCase().split(" ")[1];
      } else {
        return match.toLowerCase() === keyword.toLowerCase();
      }
    });

    if (isMatch) {
      // 包裹单词或人名并添加样式
      return `<span class="` + word_type[match.toLowerCase()] + `">${match}</span>`;
    } else {
      return match;
      // return '-'
    }
  });

  return html;
}


// function highlightWords(text, words, word_type) {
//   // 构建正则表达式，匹配单词和标点符号
//   let pattern = /[\w']+|[^\w\s]/g;

//   // 按单词和标点符号进行切分，并构建 HTML 标签
//   let html = text.replace(pattern, match => {
//     // 判断当前匹配的单词是否在数组中
//     if (words.includes(match.toLowerCase())) {
//       // 包裹单词并添加样式
//       return `<span class="` + word_type[match.toLowerCase()] + `">${match}</span>`;
//     } else {
//       return match;
//     }
//   });

//   return html
// }

function getkeywords(id) {
  let original_entities = Global.id2entities[id].filter(d => {
    return d[1] == 'PERSON'
  })
  let entities = []

  original_entities.forEach(d => {
    let words = d[0].split(' ')
    let type = d[1]
    words.forEach(word => {
      entities.push([word, type])
    })
  })




  let color_dict = { 'PERSON': '#c8c8c8', 'word_topic': d3.color(Global.topicColorScale(Global.id2topics[id][0][0])).brighter(2), 'text': 'white' }

  // console.log('entities', entities)
  // entities.push(['Trump', 'PERSON'])

  let topic_words = Global.topicsInfo['topics_keywords'][Global.id2topics[id][0][0]]
    .map(d => {
      return [d, 'word_topic']
    }).filter(d => d[0] != 'hunter')

  let inside_words = entities.concat(topic_words)

  let words = inside_words.map(d => d[0])
  let word_type = {}

  inside_words.forEach(d => {
    word_type[d[0]] = d[1]
  })

  return { 'words': words, 'word_type': word_type }
}



function splitSentence_back(id, sentence) {
  let entities = Global.id2entities[id].filter(d => {
    return d[1] == 'PERSON'
  })

  let color_dict = { 'PERSON': '#c8c8c8', 'topic': d3.color(Global.topicColorScale(Global.id2topics[id][0][0])).brighter(2), 'text': 'white' }

  // console.log('entities', entities)
  // entities.push(['Trump', 'PERSON'])

  let topic_words = Global.topicsInfo['topics_keywords'][Global.id2topics[id][0][0]]
    .map(d => {
      return [d, 'topic']
    })

  let inside_words = entities.concat(topic_words)

  let parts = splitSentenceByWords(sentence, inside_words, color_dict)
  return parts

}


function splitSentenceByWords(sentence, inside_words, color_dict) {

  let keywords = inside_words.map(d => d[0])
  let word_type = {}

  for (let word of inside_words) {
    word_type[word[0]] = word[1]
  }
  let parts = sentence.split(new RegExp(`(${keywords.join('|')})`, 'gi'));

  // 去除空格和标点符号
  parts = parts.filter(part => part.trim() !== '' && !/^\W+$/.test(part))

  let new_words = []

  for (let i = 0; i < parts.length; i++) {
    let type = 'text'
    let s = parts[i].toLowerCase()
    if (word_type[s] != undefined) {
      type = word_type[s]
      new_words.push([parts[i], type, color_dict[type]])
    } else {
      // 把parts[i] 切分成一个个单词
      let ws = splitTextIntoWords(parts[i])
      for (let i = 0; i < ws.length; i++) {
        new_words.push([ws[i], type, color_dict[type]])
      }
    }

  }
  return new_words
}

function splitTextIntoWords(text) {
  // 匹配单词和标点符号的正则表达式
  let pattern = /[\w']+|[^\w\s]/g;

  // 使用正则表达式进行切分，并返回结果
  return text.match(pattern);
}



function splitSentenceByWords_2(sentence, inside_words) {
  let result = [];
  let start = 0;
  for (let i = 0; i < words.length; i++) {
    let index = sentence.indexOf(words[i][0], start)
    if (index === -1) {
      return null;
    }
    result.push({
      text: sentence.slice(start, index).trim(),
      type: 'part'
    });
    start = index;
    result.push({
      text: words[i][0],
      type: words[i][1]
    });
    start += words[i][0].length;
  }
  result.push({
    text: sentence.slice(start).trim(),
    type: false
  })
  return result;
}

export {
  splitSentence,
  getkeywords,
  getWordsFromSentence,
  getAllWordsFromSentence,
  getKeywordsFromSentence
}
