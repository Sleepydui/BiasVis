/*
 * @Author: wakouboy
 * @Date:   2023-02-10 10:42:05
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-03-19 16:10:10
 */

// 选择了一个topic后，只剩下一个topic的文章，他们应该搞成不同的分组。。。。
// 把hexagon node 重新聚类一下 。。。。

function getTopicsNodesArray(self, leafNodes) {

  // leafNodes.forEach(d => {
  //   d.keyTopic = d.topics[0][0]
  //   d.keyTopicRatio = d.topics[0][1]
  // })

  // console.log(leafNodes)
  // 

  let topicsNodes = {}

  for (let i = 0; i < leafNodes.length; i++) {
    let kt = leafNodes[i].keyTopic
    if (topicsNodes[kt] == undefined) {
      topicsNodes[kt] = []
    }
    topicsNodes[kt].push(leafNodes[i])
  }

  let topicsNodesArray = Object.keys(topicsNodes).map(d => {
    return { 'topicKey': d, 'nodes': topicsNodes[d] }
  }).sort((a, b) => {
    return b.nodes.length - a.nodes.length
  })

  self.topic_num = topicsNodesArray.length

  self.topicsNodesArray = topicsNodesArray
}

function processNodesTopics(self, nodes) {
  let d_topics = Global.topicsInfo['documents_topics']
  let article_topics = Global.id2topics


  nodes.forEach(d => {
    let topic_strength = {}

    d.articles.forEach(a => {
      let topics = article_topics[a]
      topics.forEach(t => {
        if (topic_strength[t[0]] == undefined) {
          topic_strength[t[0]] = 0
        }
        topic_strength[t[0]] += parseFloat(t[1])
      })
    })

    let a_num = d.articles.length

    let topics = Object.keys(topic_strength).sort((a, b) => {
      return topic_strength[b] - topic_strength[a]
    }).map(d => {
      return [d, topic_strength[d] / a_num]
    })

    d.topics = topics
    d.keyTopic = d.topics[0][0]
    d.keyTopicRatio = d.topics[0][1]
    d.keyTopicPercent = d.keyTopicRatio / d3.sum(topics, t => t[1]) // 类似一个cell里面主导topic的纯度，

    // console.log(topics)
  })

  getTopicsNodesArray(self, nodes)

  return nodes

}



function processNodesTopicsWithArticles(self, nodes, articles) {
  let d_topics = Global.topicsInfo['documents_topics']
  let article_topics = Global.id2topics
  let articleSet = new Set(articles.map(d => d[0]))

  nodes.forEach(d => {
    d.articles = d.articles.filter(d => {
      return articleSet.has(d)
    })
    d.article_num = d.articles.length

    // console.log(topics)
  })

  nodes = nodes.filter(d => {
    return d.articles.length > 0
  })

  nodes.forEach(d => {
    let topic_strength = {}
    let source1_num = 0
    let source2_num = 0
    d.articles.forEach(a => {
      if (Global.articleDetails[a][Global.sourceIndex] == Global.source1name) {
        source1_num += 1
      } else {
        source2_num += 1
      }
    })
    d.source1_num = source1_num
    d.source2_num = source2_num

    d.articles.forEach(a => {
      let topics = article_topics[a]
      topics.forEach(t => {
        if (topic_strength[t[0]] == undefined) {
          topic_strength[t[0]] = 0
        }
        topic_strength[t[0]] += parseFloat(t[1])
      })

    })

    let a_num = d.articles.length

    let topics = Object.keys(topic_strength).sort((a, b) => {
      return topic_strength[b] - topic_strength[a]
    }).map(d => {
      return [d, topic_strength[d] / a_num]
    })

    d.topics = topics

    d.keyTopic = d.topics[0][0]
    d.keyTopicRatio = d.topics[0][1]
    d.keyTopicPercent = d.keyTopicRatio / d3.sum(topics, t => t[1])
  })

  getTopicsNodesArray(self, nodes)

  return nodes
}





export {
  processNodesTopics,
  processNodesTopicsWithArticles
}
