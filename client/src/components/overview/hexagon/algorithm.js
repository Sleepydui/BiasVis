var dir1 = [ // y为基数
  [1, -1], // 右上，逆时针顺序
  [1, 0],
  [1, 1],
  [0, 1],
  [-1, 0],
  [0, -1]
]

// y为偶数

var dir2 = [
  [0, -1],
  [1, 0],
  [0, 1],
  [-1, 1],
  [-1, 0],
  [-1, -1]
]

// var border_grids = {}

function dist(a, b) {
  return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]))
}




function textCollide(self, d, boundingBox) {
  let rem = 15
  let wordCanvas = self.wordCanvas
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

function getEP(self, entities, nodes, boundingBox) {

  // console.log('eeeeeeeeeeepp', nodes)
  let o_num = nodes.length
  nodes = nodes.filter(d => {
    return d.articles.length > Global.articleNumberThre
  })
  let grids_array = nodes.map(d => {
    return Global.polygons_array[d.hexagon_index].grids
  })

  let grids_set = new Set()

  if (o_num != nodes.length) {} else {
    grids_array.forEach(grids => {
      grids.forEach(p => {
        if (Global.borderGrids[p[0] + ',' + p[1]] == undefined) {
          grids_set.add(p[0] + ',' + p[1])
        }
      })
    })
  }

  // 每个node的中间也是可以放单词
  // 稍微偏移一下

  nodes.forEach(d => {
    let polygon = Global.polygons_array[d.hexagon_index]
    grids_set.add(polygon['cx'] + ',' + polygon['cy'])
  })



  let grids_points = Array.from(grids_set).map(d => {
    return [(+d.split(',')[0]) * Global.dx + 2, (+d.split(',')[1]) * Global.dy - 2]
  })


  let cx = d3.sum(grids_points, p => p[0]) / grids_points.length
  let cy = d3.sum(grids_points, p => p[1]) / grids_points.length

  grids_points.sort((a, b) => {
    return dist(a, [cx, cy]) - dist(b, [cx, cy])
  })

  let visited = {}

  for (let i = 0; i < entities.length; i++) {
    // 一个个位置放节点，知道有可以放的
    for (let j = 0; j < grids_points.length; j++) {
      let px = Math.floor(grids_points[j][0]),
        py = Math.floor(grids_points[j][1])

      if (visited[px + ',' + py]) {
        continue
      }
      entities[i].x = px
      entities[i].y = py
      if (!textCollide(self, entities[i], boundingBox)) {
        entities[i].placed = true
        break
      }
    }
  }
}


function getOutsideHexagons(cells) {
  let polygons = cells.map(d => {
    return Global.polygons_array[d]
  })

  let outsideHexagons = []

  let occupied_cells = {}

  for (let i = 0; i < polygons.length; i++) {
    let polygon = polygons[i]
    occupied_cells[polygon.x_index + ',' + polygon.y_index] = i
  }

  let borders = []

  for (let i = 0; i < polygons.length; i++) {
    let polygon = polygons[i]

    let x = polygon.x_index
    let y = polygon.y_index

    let dir = dir2

    if (y & 1) {
      dir = dir1
    }

    for (let j = 0; j < dir.length; j++) {
      let nx = x + dir[j][0],
        ny = y + dir[j][1]

      if (occupied_cells[nx + ',' + ny] == undefined) {
        // borders.push(getBorderEdge(polygon, j))
        outsideHexagons.push(Global.xy2index[nx + ',' + ny])
        occupied_cells[nx + ',' + ny] = true
      }
    }
  }

  return outsideHexagons

}


function getRegionBorders(cells, region_id) {

  let polygons = cells.map(d => {
    return Global.polygons_array[d]
  })

  let occupied_cells = {}

  for (let i = 0; i < polygons.length; i++) {
    let polygon = polygons[i]
    occupied_cells[polygon.x_index + ',' + polygon.y_index] = i
  }

  let borders = []

  for (let i = 0; i < polygons.length; i++) {
    let polygon = polygons[i]

    let x = polygon.x_index
    let y = polygon.y_index

    let dir = dir2

    if (y & 1) {
      dir = dir1
    }

    for (let j = 0; j < dir.length; j++) {
      let nx = x + dir[j][0],
        ny = y + dir[j][1]

      if (occupied_cells[nx + ',' + ny] == undefined) {
        borders.push(getBorderEdge(polygon, j))
      }
    }
  }


  return extractPath(borders, region_id)
}

function getBorderEdge(polygon, s) {

  let p1 = getBorderPoint(polygon, s)
  let p2 = getBorderPoint(polygon, (s + 1) % 6)

  return [p1, p2]

  // return [polygon.grids[s], polygon.grids[(s + 1) % 6], s, { 'x': polygon.x_index, 'y': polygon.y_index, 'r_x': }, ]
}

function getBorderPoint(polygon, s) {
  let p1 = {}

  p1['x'] = polygon.grids[s][0]
  p1['y'] = polygon.grids[s][1]
  p1['s'] = s
  p1['coordinate'] = { 'x': polygon.cx, 'y': polygon.cy, 'r_x': polygon.r_grids[s][0], 'r_y': polygon.r_grids[s][1] }

  Global.borderGrids[p1['x'] + ',' + p1['y']] = true
  return p1
}




function extractPath(edges_point, region_id) {
  // 地区可能会散开

  // console.log('edges_point', edges_point)
  if (edges_point.length == 0) {
    return []
  }


  let id2point = {}

  let num = 0

  let edgesArr = []

  let num2point = {}

  let edges = {}

  // Global.num2point = num2point

  let xyid2points = {}

  for (let edge of edges_point) {
    let id1 = edge[0]['x'] + ',' + edge[0]['y'] + ',' + edge[0]['s']
    let id2 = edge[1]['x'] + ',' + edge[1]['y'] + ',' + edge[1]['s'] // 加上了方向

    if (id2point[id1] == undefined) {
      id2point[id1] = num
      num2point[num] = edge[0]
      num = num + 1
    }

    if (id2point[id2] == undefined) {
      id2point[id2] = num
      num2point[num] = edge[1]
      num = num + 1
    }
    if (id2point[id2] == undefined || id2point[id2] == undefined) {
      console.log(id2point[id1], id2point[id2])
    }


    let xyid1 = edge[0]['x'] + ',' + edge[0]['y']
    if (xyid2points[xyid1] == undefined) {
      xyid2points[xyid1] = []
    }
    xyid2points[xyid1].push(xyid1 + ',' + edge[0]['s'])

    let xyid2 = edge[1]['x'] + ',' + edge[1]['y']
    if (xyid2points[xyid2] == undefined) {
      xyid2points[xyid2] = []
    }
    xyid2points[xyid2].push(xyid2 + ',' + edge[1]['s'])


    let edge_id1 = id2point[id1] + ',' + id2point[id2]
    let edge_id2 = id2point[id2] + ',' + id2point[id1]

    if (edges[edge_id1] || edges[edge_id2]) {
      console.log('overlapping edges')
    } else {
      edges[edge_id1] = true
      edges[edge_id2] = true
    }

    if (id2point[id1] == id2point[id2]) {
      console.log('pint overlapp', id1, id2)
    } else {
      edgesArr.push([id2point[id1], id2point[id2]]) // 原来一条边之间的两个端点
    }
  }

  for (let xyid in xyid2points) {
    let points = xyid2points[xyid]
    for (let i = 0; i < points.length; i++) {
      for (let j = i + 1; j < points.length; j++) {
        if (points[i] == points[j]) {
          continue
        }
        edgesArr.push([id2point[points[i]], id2point[points[j]]]) // 一个点拆分成两个不同的顶点，但是s，方向不同
      }
    }
  }

  // return 

  // console.log('edges', edgesArr)

  // return
  let adjGraph = {}
  let degree = {}

  let pathArr = []
  for (let j = 0; j < edgesArr.length; j++) {
    let p1 = edgesArr[j][0],
      p2 = edgesArr[j][1]
    // if(p1 == p2) console.log('???????????????')
    // 
    // if (p1 == undefined || p2 == undefined) {
    //   console.log(p1, p2, edgesArr[j])
    // }
    if (adjGraph[p1] == undefined) {
      adjGraph[p1] = []
    }
    adjGraph[p1].push(p2)

    if (adjGraph[p2] == undefined) {
      adjGraph[p2] = []
    }
    adjGraph[p2].push(p1)
    if (degree[p1] == undefined) {
      degree[p1] = 0
    }
    degree[p1]++
    if (degree[p2] == undefined) {
      degree[p2] = 0
    }
    degree[p2]++
  }


  // console.log(degree)
  // return
  let iter = 0

  let edge_visited = {}

  while (1) {
    if (iter++ > 1000) {
      console.log('loop wrong')
      console.log(degree)
      break
    }
    let left = false
    let start = -1
    for (let p in degree) {
      if (degree[p] == 1) {
        start = p
        break
      }
      if (degree[p] > 1) {
        left = true
      }
    }
    if (start == -1 && left) {
      for (let p in degree) {
        if (degree[p] > 0) {
          start = p
          break
        }
      }
    }
    if (start == -1 && left == false) {
      break
    }


    // console.log(adjGraph)

    // console.log('start', start, degree[start])
    // degree[start]--
    let arr = []
    let iter2 = 0
    arr.push(start)

    while (1) {

      if (iter++ > 1000) {
        // 阈值要大一些
        console.log('loop wrong')
        break
      }
      let found = false
      // 如何避免环路
      for (let j in adjGraph[start]) {
        let tmp = adjGraph[start][j]
        // if (degree[tmp] > 0) {
        //   arr.push(tmp)
        //   degree[start] = degree[start] - 1
        //   degree[tmp] = degree[tmp] - 1
        //   start = tmp
        //   found = true
        //   break
        // }
        //  不要回头访问！！！！
        if (tmp == start) {
          console.log('????>>>>>>>')
        }
        //  
        if (edge_visited[start + ',' + tmp] == true || edge_visited[tmp + ',' + start] == true) {
          continue
        } else {
          if (degree[tmp] > 0) {
            edge_visited[tmp + ',' + start] = true
            edge_visited[start + ',' + tmp] = true
            arr.push(tmp)
            degree[start] = degree[start] - 1
            degree[tmp] = degree[tmp] - 1
            start = tmp
            found = true

            break
          }
        }

      }

      if (!found) break
    }
    if (arr.length > 0) {
      pathArr.push(arr)
    }

  }


  let new_pathArr = pathArr.map(d => {
    let path = d.map(p => {
      return num2point[p]
    })
    return {
      'path': path,
      'region_id': region_id
    }
  })
  // console.log(pathArr)
  return new_pathArr
}


function matchNodesHexagons(nodes, hexagons) {
  // 设置到终点，匹配
  let hs = hexagons.map(d => {
    let h = Global.polygons_array[d]
    return [h.cx * Global.dx, h.cy * Global.dy]
  })
  let chx = d3.sum(hs, d => d[0]) / hs.length
  let chy = d3.sum(hs, d => d[1]) / hs.length

  hs.forEach(d => {
    d[0] = d[0] - chx
    d[1] = d[1] - chy
  })


  // console.log('hs', hs)

  let ns = nodes.map(d => {
    return [d.x, d.y]
  })

  let cnx = d3.sum(ns, d => d[0]) / ns.length
  let cny = d3.sum(ns, d => d[1]) / ns.length

  ns.forEach(d => {
    d[0] = d[0] - cnx
    d[1] = d[1] - cny
  })
  // console.log('ns', ns)



  let w = d3.range(hexagons.length).map(d => {
    return new Array(hexagons.length).fill(0)
  })


  for (let i = 0; i < hs.length; i++) {
    for (let j = 0; j < ns.length; j++) {
      w[i][j] = -1 * Math.floor(pointDis(hs[i], ns[j]) * 10000)
    }
  }
  // console.log(w)

  let matched = KM(w, hs.length)

  // for (let i = 0; i < nodes.length; i++) {
  //   let hexagon_index = matched[i]
  //   nodes[i].hexagon_index = hexagons[hexagon_index]
  // }
  // console.log('matched', matched)
  return matched

}


function pointDis(a, b) {
  return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]))
}



function KM(w, n) {
  let inf = 10000000000
  let lx = new Array(n).fill(-1 * inf)
  let ly = new Array(n).fill(0)
  let visx
  let visy
  let d = inf
  let sum = 0


  for (let i = 0; i < n; i++) {
    lx[i] = -1 * inf
    for (let j = 0; j < n; j++) {
      lx[i] = Math.max(lx[i], w[i][j])
    }
  }



  let link = new Array(n).fill(-1)

  for (let i = 0; i < n; i++) {
    let iter = 0
    while (1) {
      if (iter++ > 10000) {
        console.log('?????')
        break
      }
      visx = new Array(n).fill(0)
      visy = new Array(n).fill(0)
      if (can(i)) break
      d = inf
      for (let j = 0; j < n; j++) {
        if (visx[j]) {
          for (let k = 0; k < n; k++) {
            if (!visy[k]) {
              d = Math.min(d, lx[j] + ly[k] - w[j][k])
            }
          }
        }
      }
      if (d == inf) {
        return -1
      }
      for (let j = 0; j < n; j++) {
        if (visx[j]) {
          lx[j] -= d
        }
      }
      for (let j = 0; j < n; j++) {
        if (visy[j]) {
          ly[j] += d
        }
      }

    }


  }
  // for (let i = 0; i < n; i++) {
  //   if (link[i] > -1) {
  //     sum += w[link[i]][i]
  //   }
  // }
  // console.log(sum)

  // for (let i = 0; i < n; i++) {
  //   console.log(i + '-' + link[i])
  // }
  return link

  function can(t) {
    visx[t] = 1
    for (let i = 0; i < n; i++) {
      if (!visy[i] && lx[t] + ly[i] == w[t][i]) {
        visy[i] = 1
        if (link[i] == -1 || can(link[i])) {
          link[i] = t
          return 1
        }
      }
    }
    return 0
  }

}

function buidMeshGrids(self, edges) {
  let adjGraph = {}
  // console.log('edgesggggg', edges)
  for (let i in edges) {
    let edge = edges[i]

    // 六边形网格同一个点在不同网格不同计算，精度损失
    // console.log(edge)
    // edge[0][0] = +(edge[0][0]).toFixed(0)
    // edge[0][1] = +(edge[0][1]).toFixed(0)
    // edge[1][0] = +(edge[1][0]).toFixed(0)
    // edge[1][1] = +(edge[1][1]).toFixed(0)

    let p1 = edge[0],
      p2 = edge[1]
    let p1_str = p1[0] + ',' + p1[1]

    let p2_str = p2[0] + ',' + p2[1]
    if (adjGraph[p1_str] == undefined) {
      adjGraph[p1_str] = new Set()
    }

    adjGraph[p1_str].add(p2_str)

    if (adjGraph[p2_str] == undefined) {
      adjGraph[p2_str] = new Set()
    }
    adjGraph[p2_str].add(p1_str)
  }
  self.adjGraph = adjGraph

  Global.adjGraph = adjGraph
}

function getShortestPath(p1, p2) {

  // console.log(p1, p2)
  // 
  p1 = p1[0].toFixed(0) + ',' + p1[1].toFixed(0)
  p2 = p2[0].toFixed(0) + ',' + p2[1].toFixed(0)

  if (p1 == p2) {
    return []
  }

  let adjGraph = Global.adjGraph

  let visit = {},
    previous = {},
    iter = 0,
    tag = false

  let queue = new PriorityQueue({
    comparator: function(i, j) {
      return dis[i] - dis[j]
    }
  })

  let inQueuqe = []

  let dis = {}
  dis[p1] = 0
  // console.log(a, b)p1
  queue.queue(p1)
  inQueuqe.push(p1)
  visit[p1] = true

  while (1) {
    if (iter++ > 50000) {
      console.log('too many loop')
      break
    }
    if (queue.length == 0) {
      console.log('empty queue')
      break
    }
    let s = queue.dequeue()
    visit[s] = true
    // console.log(s)
    for (let adj of adjGraph[s]) {
      if (visit[adj]) continue
      let adj_s_dis = calDistance(adj, s)
      // console.log(adj_s_dis)
      if (dis[adj] == undefined || dis[adj] > dis[s] + adj_s_dis) {
        dis[adj] = dis[s] + adj_s_dis
        previous[adj] = s
      }
      // console.log(dis[adj])
      if (inQueuqe.indexOf(adj) >= 0) continue
      if (adj == p2) {
        tag = true
        break
      }
      queue.queue(adj)
      inQueuqe.push(adj)
    }
    if (tag) {
      break
    }
  }
  let path = []
  iter = 0
  let b = p2
  while (1) {
    if (iter++ > 10000) break
    path.push(b)
    b = previous[b]
    if (b == p1) break
  }
  path.push(p1)
  path = path.reverse()
  // console.log('path', path)
  return path
}

function calDistance(s, t) {
  let s_p = s.split(',')
  let t_p = t.split(',')

  s_p[0] = parseFloat(s_p[0])
  s_p[1] = parseFloat(s_p[1])
  t_p[0] = parseFloat(t_p[0])
  t_p[1] = parseFloat(t_p[1])

  return Math.sqrt((s_p[0] - t_p[0]) * (s_p[0] - t_p[0]) + (s_p[1] - t_p[1]) * (s_p[1] - t_p[1]))
}


function hungarianAlgorithm(w) {
  let inf = 10000000000
  let n = w.length
  let m = w[0].length
  let lx = new Array(n).fill(-1 * inf)
  let ly = new Array(m).fill(0)
  let visx
  let visy
  let d = inf
  let sum = 0


  for (let i = 0; i < n; i++) {
    lx[i] = -1 * inf
    for (let j = 0; j < m; j++) {
      lx[i] = Math.max(lx[i], w[i][j])
    }
  }



  let link = new Array(m).fill(-1)

  for (let i = 0; i < n; i++) {
    let iter = 0
    while (1) {
      if (iter++ > 10000) {
        console.log('?????')
        break
      }
      visx = new Array(n).fill(0)
      visy = new Array(m).fill(0)
      if (can(i)) break
      d = inf
      for (let j = 0; j < n; j++) {
        if (visx[j]) {
          for (let k = 0; k < m; k++) {
            if (!visy[k]) {
              d = Math.min(d, lx[j] + ly[k] - w[j][k])
            }
          }
        }
      }
      if (d == inf) {
        return -1
      }
      for (let j = 0; j < n; j++) {
        if (visx[j]) {
          lx[j] -= d
        }
      }
      for (let j = 0; j < m; j++) {
        if (visy[j]) {
          ly[j] += d
        }
      }

    }


  }
  return link

  function can(t) {
    visx[t] = 1
    for (let i = 0; i < m; i++) {
      if (!visy[i] && lx[t] + ly[i] == w[t][i]) {
        visy[i] = 1
        if (link[i] == -1 || can(link[i])) {
          link[i] = t
          return 1
        }
      }
    }
    return 0
  }

}


export {
  matchNodesHexagons,
  getRegionBorders,
  getEP,
  textCollide,
  buidMeshGrids,
  getShortestPath,
  getOutsideHexagons,
  hungarianAlgorithm
}
