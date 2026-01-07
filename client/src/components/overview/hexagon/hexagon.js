/*
 * @Author: wakouboy
 * @Date:   2023-02-09 16:20:20
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2023-04-03 22:21:35
 */

import { Queue } from '@datastructures-js/queue';
import { matchNodesHexagons, getRegionBorders, getTopicsLinks, getEP, buidMeshGrids } from './algorithm.js'

import { stopwords } from './stopwords.js'

var stopwords_dict = new Set(stopwords)

var clustering = require('density-clustering')
var dbscan = new clustering.DBSCAN()

const neighbors2 = [
  [0, -1],
  [1, 0],
  [0, 1],
  [-1, 1],
  [-1, 0],
  [-1, -1]
]

const neighbors1 = [
  [1, -1],
  [1, 0],
  [1, 1],
  [0, 1],
  [-1, 0],
  [0, -1]
]

// var visited = {}
// var boundingBox = []

// const neighbors2 = [
//   [1, 0],
//   [0, 1],
// ]

// const neighbors1 = [
//   [1, 0],
//   [1, 1],
//   [0, 1],
// ]



function calHexagonPosition(self, leafNodes, tag) {

  let id2node = {}

  leafNodes.forEach(d => {
    id2node[d.id] = d
  })

  Global.visited = {}

  Global.boundingBox = []

  Global.entitiesGroups = []

  Global.nodesGroups = []

  Global.borderGrids = {}

  // 先排布相同主题的六边形
  // leafNodes.sort((a, b) => {
  //   return a.topics[0][0] - b.topics[0][0]
  // })

  let topicsNodesArray = self.topicsNodesArray

  let borders = []

  // 应该拍个序

  for (let i = 0; i < topicsNodesArray.length; i++) {
    calLayout(self, topicsNodesArray[i].nodes, topicsNodesArray[i].topicKey, borders)
  }

  Global.nodesGroups.forEach(d => {
    Global.entitiesGroups.push(getTopText(self, d['nodes'], d['topicKey']))
  })

  getEntitiesPositions(self)


  let hexagons = leafNodes.map(d => {
    // console.log(d.hexagon_index, Global.polygons_array[d.hexagon_index])
    return {
      'hexagon': Global.polygons_array[d.hexagon_index],
      'node': d
    }
  })

  // hexagons.sort((a, b) => {
  //   return a.node.id - b.node.id
  // })


  // self.nodeid2hexagon = {}

  // hexagons.forEach(d => {
  //   self.nodeid2hexagon[d.node.id] = d
  // })

  // hexagons = getClosestCell(leafNodes, Global.dx, Global.dy)
  //   .map(d => {
  //     return {
  //       'hexagon': Global.polygons_array[d.index],
  //       'node': id2node[d.data_id]
  //     }
  //   })

  return { 'hexagons': hexagons, 'borders': borders }

}





function calLayout(self, nodes, topicKey, borders) {

  let points = nodes.map(d => {
    return [d.x, d.y]
  })

  // 5 - neighborhood radius, 2 - number of points in neighborhood to form a cluster
  let clusters = dbscan.run(points, self.radius * 5, 2)
  // let clusters = dbscan.run(points, 0, 2)

  clusters.sort((a, b) => {
    return b.length - a.length
  })

  for (let i = 0; i < dbscan.noise.length; i++) {
    clusters.push([dbscan.noise[i]]) // 异常点作为单独的，构成一个array
  }

  for (let i = 0; i < clusters.length; i++) {
    let sub_nodes = clusters[i].map(d => {
      return nodes[d]
    })
    getPositions(self, sub_nodes, i, topicKey, borders)
  }
  return borders
}


function getPositions(self, nodes, index, topicKey, borders) {

  nodes.forEach(d => {
    d.cluster_index = index
  })

  let x = d3.sum(nodes, d => d.x) / nodes.length
  let y = d3.sum(nodes, d => d.y) / nodes.length

  let pos = fromXY2Index(x, y)

  let index_x = pos[0]
  let index_y = pos[1]

  let hexagons = getHexagons(index_x, index_y, nodes.length)

  if (hexagons.length == 1) {
    nodes[0].hexagon_index = hexagons[0]
    // Global.nodesGroups.push({ 'nodes': nodes, 'topicKey': topicKey })
    // borders.push(getRegionBorders(hexagons, topicKey))
    return
  }

  borders.push(getRegionBorders(hexagons, topicKey))
  // for (let i = 0; i < nodes.length; i++) {
  //   nodes[i].hexagon_index = hexagons[i]
  // }

  // for (let i = 0; i < hexagons.length; i++) {
  //   let hg = Global.polygons_array[hexagons[i]]
  //   let hx = hg.cx * Global.dx
  //   let hy = hg.cy * Global.dy

  //   // console.log(hx, hy)
  //   nodes.sort((a, b) => {
  //     return pointDis(a, { 'x': hx, 'y': hy }) - pointDis(b, { 'x': hx, 'y': hy })
  //   })
  //   for (let j = 0; j < nodes.length; j++) {
  //     if (nodes[j].hexagon_index == undefined) {
  //       nodes[j].hexagon_index = hexagons[i]
  //       break
  //     }
  //   }
  // }

  // let w = d3.range(hexagons.length).map(d => {
  //   return new Array(hexagons.length).fill(0)
  // })

  // for (let i = 0; i < hexagons.length; i++) {
  //   let hg = Global.polygons_array[hexagons[i]]
  //   let hx = hg.cx * Global.dx
  //   let hy = hg.cy * Global.dy
  //   let p = { 'x': hx, 'y': hy }
  //   for (let j = 0; j < nodes.length; j++) {
  //     w[i][j] = -1 * Math.floor(pointDis(p, nodes[j]) * 1000)
  //   }
  // }
  let matched = matchNodesHexagons(nodes, hexagons)

  for (let i = 0; i < nodes.length; i++) {
    let hexagon_index = matched[i]
    nodes[i].hexagon_index = hexagons[hexagon_index]
  }

  // Global.entitiesPositions.push(getEntitiesPositions(self, nodes, topicKey))
  Global.nodesGroups.push({ 'nodes': nodes, 'topicKey': topicKey })

}

function getTopText(self, nodes, topicKey) {
  let entity_fre = {}
  let all_articles_num = 0


  if (self.text_mode == 'keyword') {
    for (let i = 0; i < nodes.length; i++) {
      let articles = nodes[i].articles
      all_articles_num += articles.length
      for (let article of articles) {
        let entities = Global.id2words[article]
        for (let e of entities) {
          // if(e == "新京报") {
          //   console.log(e)
          //   console.log(stopwords_dict)
          //   console.log(stopwords_dict.has(e))
          // }
          if (e == 'coronavir') {
            e = 'coronavirous'
          }
          if (stopwords_dict.has(e)) {
            // console.log(e)
            continue
          }
          if (entity_fre[e] == undefined) {
            entity_fre[e] = 0
          }
          entity_fre[e] += 1
        }
      }
    }
  } else {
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

  }

  function relevanc(d, ef) {
    return 0.6 * ef / Global.all_entity_fre[d] + (1 - 0.6) * ef / all_articles_num // 参考 pyLDAvis中单词的relevance
  }


  let top_entities = Object.keys(entity_fre).filter(d => {
    return Global.all_entity_fre[d] != undefined
  })
    .map(d => {
      return [d, entity_fre[d], relevanc(d, entity_fre[d]), Global.all_entity_fre[d]]
    })


  top_entities.sort((a, b) => {
    return b[2] - a[2]
  })

  top_entities = top_entities.slice(0, nodes.length)

  // console.log(top_entities)

  return {
    'top_entities': top_entities,
    'nodes': nodes,
    'topic': topicKey
  }
}


function getEntitiesPositions(self) {
  let entitiesGroups = Global.entitiesGroups

  Global.boundingBox = []

  let fontSizeScale = d3.scaleLinear().range([8, 24])
  let max_e = -1
  let min_e = 1000

  if (self.text_mode == 'keyword') {
    for (let eg of entitiesGroups) {
      for (let e of eg['top_entities']) {
        max_e = Math.max(max_e, e[1])
        min_e = Math.min(min_e, e[1])
      }
    }
  } else {
    for (let eg of entitiesGroups) {
      for (let e of eg['top_entities']) {
        max_e = Math.max(max_e, e[2])
        min_e = Math.min(min_e, e[2])
      }
    }
  }



  fontSizeScale.domain([min_e, max_e])

  // console.log('maxxxx', max_e, min_e)

  for (let eg of entitiesGroups) {
    if (self.text_mode == 'keyword') {
      eg['top_entities'].forEach(d => {
        d.size = fontSizeScale(d[1])
        d.word = d[0]
      })
    } else {
      eg['top_entities'].forEach(d => {
        d.size = fontSizeScale(d[2])
        let words = d[0].split(' ')
        let name = ''
        if (words.length > 1) {
          for (let i = 0; i < words.length - 1; i++) {
            name = name + words[i][0] + '. '
          }
          name = name + words[words.length - 1]
        } else {
          name = words[0]
        }
        d.word = name
      })
    }
    getEP(self, eg['top_entities'], eg['nodes'], Global.boundingBox)
    eg['top_entities'] = eg['top_entities'].filter(d => d.placed)
  }

}




function getHexagons(x, y, num) {
  let visited = Global.visited
  let hexagons = []
  let iter = 0
  let pqueue = new Queue()
  let inqueue = {}
  let init_x = x
  let init_y = y

  pqueue.push([x, y])

  // 应该先找到一个空的地区后，在拍节点
  // 如果一开始不是非空的地区，会导致节点都散开

  while (1) {
    let current_pos = pqueue.pop()
    let index = Global.xy2index[current_pos[0] + ',' + current_pos[1]]
    if (index != undefined) {
      if (!visited[index]) {
        init_x = current_pos[0]
        init_y = current_pos[1]
        break
      }
    }
    if (iter++ > 1000) {
      console.log('wrong!!!!!!!')
    }
    updateQueue(pqueue, current_pos, inqueue)
  }

  while (pqueue.length > 0) {
    pqueue.pop()
  }

  pqueue.push([init_x, init_y])

  while (1) {
    let current_pos = pqueue.pop()
    if (current_pos == null) {
      console.log('not enough hexagons')
      break
    }
    let index = Global.xy2index[current_pos[0] + ',' + current_pos[1]]
    if (index != undefined) {
      if (!visited[index]) {
        visited[index] = true
        hexagons.push(index)
        if (hexagons.length >= num) {
          break
        }
      }
    }
    if (iter++ > 1000) {
      console.log('wrong!!!!!!!')
    }
    updateQueue(pqueue, current_pos, inqueue)
  }

  return hexagons
}
//


function updateQueue(pqueue, pos, inqueue) {
  let neighbors = neighbors2

  if (pos[1] & 1) {
    neighbors = neighbors1
  }
  let index_array = d3.range(neighbors.length)
  for (let i = 0; i < neighbors.length; i++) {
    let new_i = index_array[i]
    let dx = neighbors[new_i][0],
      dy = neighbors[new_i][1]
    let new_pos = [pos[0] + dx, pos[1] + dy]
    if (new_pos[0] < 0 || new_pos[1] < 0) {
      continue
    }
    if (new_pos[0] > Global.x_num || new_pos[1] > Global.y_num) {
      continue
    }
    if (!inqueue[new_pos[0] + ',' + new_pos[1]]) {
      pqueue.push(new_pos)
      inqueue[new_pos[0] + ',' + new_pos[1]] = true
    }
  }
}

function hDis(a, b) {
  return Math.abs(a.x - b.x) + Math.abs(a.y - b.y)
}




function generateHexagon(self, x_num, y_num) {


  let sqrt3 = Math.sin(Math.PI / 3)

  var polygons = d3.range(0, x_num).map(x => {
    return d3.range(0, y_num).map(y => {
      return {
        'x_index': x,
        'y_index': y,
        'grids': [
          [2 * x + 1 + (y & 1), 3 * y], // 由上，顺时针, 在坐标系中
          [2 * x + 2 + (y & 1), 3 * y + 1],
          [2 * x + 2 + (y & 1), 3 * y + 3],
          [2 * x + 1 + (y & 1), 3 * y + 4],
          [2 * x + (y & 1), 3 * y + 3],
          [2 * x + (y & 1), 3 * y + 1]
        ],

        'r_grids': [ // 以中心为原点，坐标，半径为单位1
          [0, -1],
          [sqrt3, -0.5],
          [sqrt3, 0.5],
          [0, 1],
          [-1 * sqrt3, 0.5],
          [-1 * sqrt3, -0.5]
        ],

        // 'cx': 2 * x + 1 + (y & 1),
        // 'cy': 3 * y + 2


        'cx': 2 * x + 1 + (y & 1),
        'cy': 3 * y + 2
        // 由顶部顺时针
      }
    })
  })

  Global.polygons_matrix = polygons

  let polygons_array = []

  polygons.forEach(d => {
    polygons_array = polygons_array.concat(d)
  })

  let edges = []

  polygons_array.forEach(d => {
    for (let i = 0; i < d.r_grids.length; i++) {
      let p1 = [d.grids[i][0], d.grids[i][1]],
        p2 = [d.grids[(i + 1) % 6][0], d.grids[(i + 1) % 6][1]]
      edges.push([p1, p2])
    }
  })

  buidMeshGrids(self, edges)


  Global.polygons_array = polygons_array

  let xy2index = {}
  let cxcy2index = {}

  Global.polygons_array.forEach((d, i) => {
    xy2index[d.x_index + ',' + d.y_index] = i
    cxcy2index[d.cx + ',' + d.cy] = i
  })

  Global.hexagonGrids = [
    [0, -1],
    [sqrt3, -0.5],
    [sqrt3, 0.5],
    [0, 1],
    [-1 * sqrt3, 0.5],
    [-1 * sqrt3, -1 * 0.5]
  ]

  Global.xy2index = xy2index
  Global.cxcy2index = cxcy2index

  return polygons_array

}

function getClosestCell(_nodes, dx, dy) {

  let occupied_cells = []
  let nodes = _nodes.map(d => {
    return { 'x': d.x, 'y': d.y, 'id': d.id }
  })

  nodes.sort((a, b) => {
    return a.x - b.x
  })

  let visited = {}


  nodes.forEach(node => {
    let x = node.x,
      y = node.y

    let cx = Math.round(x / dx),
      cy = Math.round(y / dy)

    let index_y = Math.round((cy - 2) / 3)

    let index_x = 0

    if (index_y & 1) {
      index_x = Math.round((cx - 2) / 2)
    } else {
      index_x = Math.round((cx - 1) / 2)
    }
    let iter = 0
    let index = Global.xy2index[index_x + ',' + index_y]

    let pqueue = new Queue()
    let inqueue = {}

    updateQueue(pqueue, [index_x, index_y], inqueue)

    while (1) {
      let current_pos = pqueue.pop()
      index = Global.xy2index[current_pos[0] + ',' + current_pos[1]]
      if (!visited[index]) {
        visited[index] = true
        break
      }

      if (iter++ > 1000) {
        console.log('wrong!!!!!!!')
      }
      updateQueue(pqueue, current_pos, inqueue)
    }
    occupied_cells.push({ 'index': index, 'data_id': node.id })
  })

  function updateQueue(pqueue, pos, inqueue) {
    let neighbors = neighbors2

    if (pos[1] & 1) {
      neighbors = neighbors1
    }
    let index_array = d3.range(neighbors.length)
    for (let i = 0; i < neighbors.length; i++) {
      let new_i = index_array[i]
      let dx = neighbors[new_i][0],
        dy = neighbors[new_i][1]
      let new_pos = [pos[0] + dx, pos[1] + dy]

      if (new_pos[0] < 0 || new_pos[1] < 0) {
        continue
      }

      if (new_pos[0] > Global.x_num || new_pos[1] > Global.y_num) {
        continue
      }
      if (!inqueue[new_pos[0] + ',' + new_pos[1]]) {
        pqueue.push(new_pos)
        inqueue[new_pos[0] + ',' + new_pos[1]] = true
      }
    }
  }


  return occupied_cells
}

function fromXY2Index(x, y) {
  let dx = Global.dx
  let dy = Global.dy
  let cx = Math.round(x / dx),
    cy = Math.round(y / dy)

  let index_y = Math.round((cy - 2) / 3)

  let index_x = 0

  if (index_y & 1) {
    index_x = Math.round((cx - 2) / 2)
  } else {
    index_x = Math.round((cx - 1) / 2)
  }

  return [index_x, index_y]

}



export {
  generateHexagon,
  getClosestCell,
  calHexagonPosition,
  getTextPosition,
  fromXY2Index,
  getHexagons,
  getTopText,
  getEntitiesPositions
}
