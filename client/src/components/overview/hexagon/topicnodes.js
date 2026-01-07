/*
 * @Author: wakouboy
 * @Date:   2023-02-19 20:54:39
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-04-03 22:17:51
 */
// 把每一组topic的节点放在一起
// 
var visited = {}

var sqrt3 = Math.sqrt(3) / 2

import { getShortestPath, getRegionBorders, matchNodesHexagons, getOutsideHexagons, hungarianAlgorithm } from './algorithm.js'
import { getHexagons, fromXY2Index, getTopText, getEntitiesPositions } from './hexagon.js'
import { findMinimumSpanningTree } from './minimum_spanning_tree.js'

// 也可以考虑一下节点，编码所有的topic比例？

function calTopicsNodesPosition(self, articles, callback, tag) {

  let topicsNodesArray = self.topicsNodesArray

  topicsNodesArray.sort((a, b) => {
    return b.nodes.length - a.nodes.length
  })

  if (tag == 'part') {
    let aSet = new Set(articles)
    topicsNodesArray.forEach(t => {
      t.nodes.forEach(n => {
        n.articles = n.all_articles.filter(d => {
          return aSet.has(d)
        })
        n.source1_num = n.articles.filter(d => {
          return Global.articleDetails[d][Global.sourceIndex] == Global.source1name
        }).length

        n.source2_num = n.articles.filter(d => {
          return Global.articleDetails[d][Global.sourceIndex] == Global.source2name
        }).length
        // console.log(n.articles.length, n.all_articles)
      })
    })
  } else {
    topicsNodesArray.forEach(t => {
      t.nodes.forEach(n => {
        n.articles = n.all_articles
        n.source1_num = n.all_source1_num
        n.source2_num = n.all_source2_num
      })
    })
  }


  Global.entitiesGroups = []
  Global.nodesGroups = []

  Global.borders = []

  Global.coastLines = []

  Global.boundingBox = []

  Global.borderGrids = {}

  let links = getTopicsLinks(self, articles)

  links.sort((a, b) => {
    return b.weight - a.weight
  })

  let topics_links = links.map(d => {
    return [d.source, d.target, d.weight]
  })

  // links = links.slice(0, 20)

  visited = {}

  topicsNodesArray.forEach(d => {
    let ratio = 1
    if (d.nodes.length < 10) {
      ratio = 1.6
    }
    d.radius = Math.sqrt(d.nodes.length) * self.radius * ratio
  })

  console.log('topics nodes array', topicsNodesArray)

  forceLayout(self, topicsNodesArray, topics_links, links, callback, tag)

}



// function treeLayout(self, topicsNodesArray, links) {
//   function getTree(links) {}

// }

function forceLayout(self, topicsNodesArray, topics_links, links, callback, tag) {

  if (Global.map_node2hexagon != undefined) {
    Global.visited = {}

    let hexagons = getTopicsHexagons(self, topicsNodesArray)

    getTopicsPath(self, topicsNodesArray, topics_links)

    Global.nodesGroups.forEach(d => {
      Global.entitiesGroups.push(getTopText(self, d['nodes'], d['topicKey']))
    })
    getEntitiesPositions(self)

    callback(hexagons, tag)


  } else {

    topicsNodesArray.forEach(d => {
      d.x = 0
      d.y = 0
    })
    const simulation = d3.forceSimulation(topicsNodesArray)
      .force("link", d3.forceLink(links).id(d => d.topicKey)
        // .distance(d => {
        //   return d.source.radius + d.target.radius
        //   // console.log(d.weight)
        //   // return d.weight
        // })
      )
      .force("charge", d3.forceManyBody().strength(-1300))
      .force('collision', d3.forceCollide().radius(d => d.radius * 1.4))
      .force("center", d3.forceCenter(self.canvas_size / 2, self.canvas_size / 2))
    // .alphaTarget(0.01)


    let g = self.svg.append('g')

    let widthScale = d3.scaleLinear().domain([0, d3.max(links, d => d.weight)]).range([0, 6])



    let topicsBubbles = g.selectAll('circle')
      .data(topicsNodesArray)
      .enter()
      .append('circle')
      .attr('r', d => {
        return d.radius
      })
      .attr('fill', d => {
        return 'none'
      })
      .attr('stroke', d => {
        return Global.topicColorScale(d.topicKey)
      })
      .attr('stroke-width', 0)

    let topicsLinks = g.selectAll('line')
      .data(links)
      .enter()
      .append('line')
      .attr('x1', d => d.source.x)
      .attr('x2', d => d.target.x)
      .attr('y1', d => d.source.y)
      .attr('y2', d => d.target.y)
      .attr('stroke', d => {
        return 'gray'
      })
      .attr('stroke-width', d => {
        return 0
        // return widthScale(d.weight)
      })

    // let new_nodes = []

    simulation
      .on('tick', ticked) // 这个不能注释..，因为迭代过程中修改了点的边界位置
      .on('end', () => {
        ticked()
        // console.log('topicsNodesArray', topicsNodesArray)
        Global.visited = {}
        Global.topicNodePos = {}
        topicsNodesArray.forEach(d => {
          Global.topicNodePos[d.topicKey] = { 'x': d.x, 'y': d.y }
        })
        let hexagons = getTopicsHexagons(self, topicsNodesArray)
        getTopicsPath(self, topicsNodesArray, topics_links)

        Global.nodesGroups.forEach(d => {
          Global.entitiesGroups.push(getTopText(self, d['nodes'], d['topicKey']))
        })
        getEntitiesPositions(self)

        callback(hexagons, tag)

      })

    function ticked() {
      topicsBubbles
        .attr('cx', d => {
          if (d.x - d.radius < 0) {
            d.x = d.radius
          }
          if (d.x + d.radius > self.canvas_size) {
            d.x = self.canvas_size - d.radius
          }
          return d.x
        })
        .attr('cy', d => {
          if (d.y - d.radius < 0) {
            d.y = d.radius
          }
          if (d.y + d.radius > self.canvas_size) {
            d.y = self.canvas_size - d.radius
          }
          return d.y
        })

      // topicsLinks
      //   .attr('x1', d => d.source.x)
      //   .attr('x2', d => d.target.x)
      //   .attr('y1', d => d.source.y)
      //   .attr('y2', d => d.target.y)
    }

  }



}

function getTopicsHexagons(self, topicsNodesArray) {
  let output = []
  let nodeid2index = {}
  if (Global.map_node2hexagon != undefined) {
    for (let i = 0; i < topicsNodesArray.length; i++) {
      let t_nodes = topicsNodesArray[i].nodes
      for (let j = 0; j < t_nodes.length; j++) {
        t_nodes[j].hexagon_index = Global.map_node2hexagon[t_nodes[j].id]
        output.push({ 'hexagon': Global.polygons_array[Global.map_node2hexagon[t_nodes[j].id]], 'node': t_nodes[j] })
      }
      Global.borders.push(getRegionBorders(topicsNodesArray[i].nodes.map(d => d.hexagon_index), topicsNodesArray[i].topicKey))
      // if()
      Global.nodesGroups.push({ 'nodes': topicsNodesArray[i].nodes, 'topicKey': topicsNodesArray[i].topicKey })
    }
  } else {
    for (let i = 0; i < topicsNodesArray.length; i++) {
      let pos = fromXY2Index(topicsNodesArray[i].x, topicsNodesArray[i].y)
      let hexagons = getHexagons(pos[0], pos[1], topicsNodesArray[i].nodes.length)
      let matched = matchNodesHexagons(topicsNodesArray[i].nodes, hexagons)
      let t_nodes = topicsNodesArray[i].nodes
      for (let j = 0; j < t_nodes.length; j++) {
        let hexagon_index = matched[j]
        t_nodes[j].hexagon_index = hexagons[hexagon_index]
        nodeid2index[t_nodes[j].id] = hexagons[hexagon_index]
        // self.nodeid2hexagon[topicsNodesArray[i].nodes[j].id]['hexagon'] = Global.polygons_array[hexagons[hexagon_index]]
        output.push({ 'hexagon': Global.polygons_array[hexagons[hexagon_index]], 'node': t_nodes[j] })
      }
      Global.borders.push(getRegionBorders(topicsNodesArray[i].nodes.map(d => d.hexagon_index), topicsNodesArray[i].topicKey))
      Global.nodesGroups.push({ 'nodes': topicsNodesArray[i].nodes, 'topicKey': topicsNodesArray[i].topicKey })
    }
  }

  getCoastLines(self, topicsNodesArray)

  // saveLayout(nodeid2index)

  return output
}

function saveLayout(nodeid2index) {
  const jsonStr = JSON.stringify({
    'nodeid2index': nodeid2index,
    'topic_pos': Global.topicNodePos
  });
  const blob = new Blob([jsonStr], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.download = 'layout.json';
  link.href = url;
  link.click();
}

function getCoastLines(self, topicsNodesArray) {

  Global.hexagonDis = {}
  Global.topicNodeBorderInfo = {}
  for (let i = 0; i < topicsNodesArray.length; i++) {
    let topicKey = topicsNodesArray[i].topicKey
    let t_nodes = topicsNodesArray[i].nodes
    let hs = t_nodes.map(d => d.hexagon_index)
    let sideHexagons = getOutsideHexagons(hs)

    Global.topicNodeBorderInfo[topicKey] = {}

    Global.topicNodeBorderInfo[topicKey]['sideHexagons'] = sideHexagons

    // console.log('original hexagons', hs)
    let all_hs = hs.concat(sideHexagons)
    // console.log('side hexagons', sideHexagons)
    // console.log(all_hs)
    let sideBorder = getRegionBorders(all_hs, topicKey)

    Global.topicNodeBorderInfo[topicKey]['coastLine'] = { 'path': sideBorder[0], 'topicKey': topicKey }

    Global.topicNodeBorderInfo[topicKey]['coastLinePersons'] = calCoastLinePersons(self, t_nodes, topicKey, sideHexagons)


    // console.log(sideHexagons)
    // Global.borders.push(getRegionBorders(topicsNodesArray[i].nodes.map(d => d.hexagon_index), topicsNodesArray[i].topicKey))
  }

}

function calCoastLinePersons(self, nodes, topicKey, c_hexagons) {

  nodes = nodes.filter(d => {
    return d.articles.length > Global.articleNumberThre
  })

  let entity_fre = {}
  let all_articles_num = 0

  if (nodes.length == 0) {
    return []
  }

  for (let i = 0; i < nodes.length; i++) {
    let articles = nodes[i].articles
    all_articles_num += articles.length
    for (let article of articles) {
      let entities = Global.id2entities[article].filter(d => {
        return d[1] == 'PERSON'
      })
      for (let e of entities) {
        if (entity_fre[e[0]] == undefined) {
          entity_fre[e[0]] = 0
        }
        entity_fre[e[0]] += 1
      }
    }
  }


  function relevanc(d, ef) {
    return 0.5 * ef / Global.all_entity_fre[d] + (1 - 0.5) * ef / all_articles_num // 参考 pyLDAvis中单词的relevance
  }

  // function relevanc(d, ef) {
  //   let tf = ef / all_articles_num
  //   let idf = Math.log(10000000 / Global.all_entity_fre[d])

  //   return tf * idf
  // }



  let top_entities = Object.keys(entity_fre).filter(d => {
      return Global.all_entity_fre[d] != undefined
    })
    .map(d => {
      return [d, entity_fre[d], relevanc(d, entity_fre[d]), Global.all_entity_fre[d]]
    })

  top_entities.sort((a, b) => {
    return b[1] - a[1]
  })


  top_entities = top_entities.slice(0, 20) // 过滤掉太低频的词

  top_entities = top_entities.filter(d => {
    return d[0] != 'joe biden' && d[0] != 'donald trump' && d[0] != 'x. jinping'
  })

  top_entities.sort((a, b) => {
    return b[2] - a[2]
  })

  // console.log('top_entities', top_entities, top_entities)

  // console.log('top_entities', top_entities[0][0], top_entities[0][1])

  // ['john mccain', 6, 0.20523138832997986, 21]

  // top_entities = top_entities.slice(0, 3)

  let big_e = top_entities[0]

  if (Global.data_name == 'unrest') {
    top_entities = top_entities.filter(d => {
      return d[1] > all_articles_num * 0.12 && d[1] > 10
    })
  } else {
    top_entities = top_entities.filter(d => {
      return d[1] > all_articles_num * 0.19 && d[1] > 10
    })
  }
  if (top_entities.length == 0) {
    if (big_e[1] > 3) {
      top_entities.push(big_e)
    }
  }

  top_entities = top_entities.splice(0, Math.floor(c_hexagons.length / 4)) // 放的实体数量，不超过可以放置空间的一半；


  if (top_entities.length == 0) {
    return []
  }

  let w = []

  // 实体放在 六边形 j 处的 权重
  // 

  for (let i = 0; i < top_entities.length; i++) {
    w.push([])
    for (let j = 0; j < c_hexagons; j++) {
      w[i].push(0) // 
    }
  }

  for (let i = 0; i < top_entities.length; i++) {
    let e = top_entities[i][0]
    let related_hs = []
    // console.log(e)
    for (let j = 0; j < nodes.length; j++) {
      let articles = nodes[j].articles
      if (articles.length == 0) {
        continue
      }
      let hexagon_index = nodes[j].hexagon_index
      let fre = 0
      for (let article of articles) {
        let entities = Global.id2entities[article].filter(d => {
          return d[1] == 'PERSON'
        }).map(d => d[0])

        if (entities.indexOf(e) >= 0) {
          fre = fre + 1
        }
      }

      if (fre > 0) {
        related_hs.push([hexagon_index, fre, articles.length])
      }
    }





    related_hs.sort((a, b) => {
      return b[1] - a[1]
    })


    // let 

    let big_h = related_hs[0]

    related_hs = related_hs.filter(d => {
      return d[1] / d[2] > 0.5 && d[1] > all_articles_num / nodes.length
    })

    if (related_hs.length == 0) {
      related_hs.push(big_h)
    }

    // related_hs = related_hs.filter(d => {
    //   return d[1] > 10
    // })

    // console.log(related_hs)

    top_entities[i].related_hexagons = related_hs

    for (let j = 0; j < c_hexagons.length; j++) {
      w[i][j] = -1 * Math.floor(myDis(c_hexagons[j], related_hs) * 1000)
      // Global.hexagonDis[c_hexagons[j]] = Math.floor(-1 * w[i][j] / 1000) + 
      Global.hexagonDis[c_hexagons[j]] = Global.polygons_array[related_hs[0][0]]
    }
  }




  // console.log('topicKey', topicKey)

  // console.log(w)
  // w = [
  //   [2, 3, 4, 5],
  //   [0, 0, 0, 6],
  //   [0, 2, 0, 0]
  // ]
  //


  let matched = hungarianAlgorithm(w) // w[i] 表示 右侧的点，对应左侧的index，-1biaoshi meiyou匹配



  let center = getCenter(c_hexagons)

  for (let j = 0; j < matched.length; j++) {
    if (matched[j] != -1) {
      top_entities[matched[j]]['hexagon'] = Global.polygons_array[c_hexagons[j]]
      top_entities[matched[j]]['hexagon_direction'] = judgeDirection(Global.polygons_array[c_hexagons[j]], center)
    }
  }



  return top_entities



  function myDis(h, h_array) {
    let dis = 0
    for (let i = 0; i < h_array.length; i++) {
      dis = dis + polygon_dis(h, h_array[i][0]) * h_array[i][1] // 距离越近越好
      // dis = dis + polygon_dis(h, h_array[i][0])
    }
    return dis
  }

  function polygon_dis(h1, h2) {
    // console.log(h1, h2)
    let p1 = Global.polygons_array[h1]
    let p2 = Global.polygons_array[h2]

    let x1 = p1.cx * Global.dx
    let y1 = p1.cy * Global.dy
    let x2 = p2.cx * Global.dx
    let y2 = p2.cy * Global.dy

    return Math.sqrt((x1 - x2) * (x1 - x2) + (y1 - y2) * (y1 - y2))
  }



}

function getCenter(hs) {

  let polygons = hs.map(d => {
    return Global.polygons_array[d]
  })

  let x = d3.sum(polygons, d => {
    return d.cx * Global.dx
  }) / polygons.length

  let y = d3.sum(polygons, d => {
    return d.cy * Global.dy
  }) / polygons.length

  return [x, y]

}

function judgeDirection(p, c) {
  let x = p.cx * Global.dx
  let y = p.cy * Global.dy

  let dx = x - c[0]
  let dy = y - c[1]

  if (dy > 0 && Math.abs(dx) <= dy) return 'up'

  if (dx < 0 && Math.abs(dy) <= Math.abs(dx)) return 'left'

  if (dy < 0 && Math.abs(dy) >= Math.abs(dx)) return 'bottom'

  if (dx > 0 && dx >= Math.abs(dy)) return 'right'
}




function getTopicsPath(self, topics_nodes, topics_links) {
  let id2node = {}

  // console.log(topics_nodes, topics_links)
  topics_nodes.forEach(d => {
    id2node[d.topicKey] = d
    d.x = Global.topicNodePos[d.topicKey].x
    d.y = Global.topicNodePos[d.topicKey].y
  })

  let paths_points = []

  for (let i = 0; i < topics_links.length; i++) {
    let t_node1 = id2node[topics_links[i][0]]
    let t_node2 = id2node[topics_links[i][1]]
    let points = getPath(self, t_node1, t_node2)
    paths_points.push({ 'topics': [topics_links[i][0], topics_links[i][1]], 'points': points, 'weight': topics_links[i][2] })
  }
  self.paths_points = paths_points
}

function getPath(self, node1, node2) {

  return [
    [node1.x, self.canvas_size - node1.y],
    [node2.x, self.canvas_size - node2.y]
  ]



  let hexagons1 = node1.nodes.map(d => {
    return Global.polygons_array[d.hexagon_index]
  })
  let hexagons2 = node2.nodes.map(d => {
    return Global.polygons_array[d.hexagon_index]
  })

  let min_dis = 1000000
  let h1, h2

  for (let i = 0; i < hexagons1.length; i++) {
    for (let j = 0; j < hexagons2.length; j++) {
      let p1 = [hexagons1[i].cx, hexagons1[i].cy]
      let p2 = [hexagons2[j].cx, hexagons2[j].cy]
      let d = distance(p1, p2)
      if (d < min_dis) {
        min_dis = d
        h1 = hexagons1[i]
        h2 = hexagons2[j]
      }
    }
  }

  min_dis = 10000000

  let p1, p2



  for (let i = 0; i < h1.grids.length; i++) {
    for (let j = 0; j < h2.grids.length; j++) {
      let d = distance(h1.grids[i], h2.grids[j])
      if (d < min_dis) {
        min_dis = d
        p1 = h1.grids[i]
        p2 = h2.grids[j]
      }
    }
  }

  // let points = getShortestPath(p1, p2).map(d => {
  //   return [+d.split(',')[0], +d.split(',')[1]]
  // })

  let points = [p1, p2].map(p => [p[0] * Global.dx, self.canvas_size - p[1] * Global.dy])
  // console.log(points)

  return points

  // 原始的坐标系，x,y 需要乘以一个系数修正，才能用欧氏距离
  function distance(p1, p2) {
    let x1 = p1[0] * sqrt3
    let x2 = p2[0] * sqrt3
    let y1 = p1[1] * 0.5
    let y2 = p2[1] * 0.5

    return Math.sqrt((x1 - x2) * (x1 - x2) + (y1 - y2) * (y1 - y2))

    // return Math.sqrt((p1[0] - p2[0]) * (p1[0] - p2[0]) + (p1[1] - p2[1]) * (p1[1] - p2[1]))
  }

}

function getTopicsLinks(self, articles) {
  let topic_ids = self.topicsNodesArray.map(d => d.topicKey)
  let weighted_links = {}

  for (let i = 0; i < topic_ids.length; i++) {
    weighted_links[topic_ids[i]] = {}
    for (let j = 0; j < topic_ids.length; j++) {
      weighted_links[topic_ids[i]][topic_ids[j]] = 0
    }
  }



  let articles_topics = articles.map(d => Global.id2topics[d])

  for (let i = 0; i < articles_topics.length; i++) {
    let topics = articles_topics[i]
    for (let j = 0; j < topics.length; j++) {
      let t1 = topics[j][0]
      if (topics[j][1] < 0.1) {
        continue
      }
      for (let k = j + 1; k < topics.length; k++) {
        let t2 = topics[k][0]

        if (topics[k][1] < 0.1) {
          continue
        }

        weighted_links[t1][t2] += topics[k][1] // topic 关联强度，去二者较小值
        weighted_links[t2][t1] += topics[k][1] // topic
      }
    }
  }

  // for (let i = 0; i < articles_topics.length; i++) {
  //   let topics = articles_topics[i]
  //   if (topics.length < 2) {
  //     continue
  //   }
  //   let t1 = topics[0][0],
  //     f1 = topics[0][1],
  //     t2 = topics[1][0],
  //     f2 = topics[1][1]

  //   // weighted_links[t1][t2] += topics[k][1]
  //   // weighted_links[t2][t1] += topics[k][1] 

  //   if (Math.sqrt(f1 * f2) > 0.3) {
  //     // 理想是0.5
  //     if (weighted_links[t1] != undefined && weighted_links[t2] != undefined) {
  //       weighted_links[t1][t2] += f1
  //       weighted_links[t2][t1] += f1
  //     }
  //   }

  // }

  let links = []

  let added_link = {}


  // 找最大生成树，图布局效果好一些
  // 

  // let graph = {
  //   'vertices': topic_ids.map(d => d),
  //   'edges': []
  // }

  // for (let i = 0; i < topic_ids.length; i++) {
  //   for (let j = i + 1; j < topic_ids.length; j++) {
  //     graph.edges.push({ 'source': topic_ids[i], 'target': topic_ids[j], 'weight': -1 * weighted_links[topic_ids[i]][topic_ids[j]] })
  //   }
  // }

  // let mstEdges = findMinimumSpanningTree(graph)
  // mstEdges.forEach(d => {
  //   d.weight = -1 * d.weight
  // })

  // return mstEdges
  // console.log("?????????", mstEdges)

  // 
  // 找最大的连接，但是布局效果不好，有向边
  // let link_dict = {}
  // for (let i = 0; i < topic_ids.length; i++) {
  //   let max_w = 0
  //   let t = -1
  //   let s = i
  //   for (let j = 0; j < topic_ids.length; j++) {
  //     if (max_w < weighted_links[topic_ids[s]][topic_ids[j]]) {
  //       max_w = weighted_links[topic_ids[s]][topic_ids[j]]
  //       t = j
  //     }
  //   }
  //   if (added_link[s + ',' + t] == undefined) {
  //     if (added_link[t + ',' + s] == undefined) {
  //       let a = { 'source': topic_ids[s], 'target': topic_ids[t], 'weight': weighted_links[topic_ids[s]][topic_ids[t]], 'direction': 'one' }
  //       links.push(a)
  //       added_link[s + ',' + t] = true
  //       link_dict[s + ',' + t] = a
  //       // added_link[t + ',' + s] = true
  //     }
  //   } else {
  //     link_dict[t + ',' + s]['direction'] = 'two'
  //   }
  // }

  for (let i = 0; i < topic_ids.length; i++) {
    for (let j = i + 1; j < topic_ids.length; j++) {
      links.push({ 'source': topic_ids[i], 'target': topic_ids[j], 'weight': weighted_links[topic_ids[i]][topic_ids[j]] })
    }
  }

  // console.log('topics links', links)
  return links
}

export {
  calTopicsNodesPosition
}
