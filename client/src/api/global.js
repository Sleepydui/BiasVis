/*
 * @Author: wakouboy
 * @Date:   2022-01-13 21:25:26
 * @Last Modified by:   wakouboy
 * @Last Modified time: 2022-08-24 16:09:35
 */
window.Global = {
  'current_shown_level': 2,
  'hexagons_shown_in_level': 2,
  'curren_shown_hexagons': []
}


function calVectorDistance(va, vb) {
  let d = 0

  for (let i = 0; i < va.length; i++) {
    d = d + (va[i] - vb[i]) * (va[i] - vb[i])
  }
  return Math.sqrt(d)
}


Global.calVectorDistance = calVectorDistance


function calCosineDistance(va, vb) {

  let d = 0
  let la = 0
  let lb = 0

  for (let i = 0; i < va.length; i++) {
    d = d + va[i] * vb[i]
    la = la + va[i] * va[i]
    lb = lb + vb[i] * vb[i]
  }

  if (la == 0 || lb == 0) {
    return 0
  }

  return d / Math.sqrt(la) / Math.sqrt(lb)
}

function calContentCosineSimilarity(va, vb) {

  let d = 0
  let la = 0
  let lb = 0

  for (let i = 0; i < va.length; i++) {
    d = d + va[i] * vb[i]
    la = la + va[i] * va[i]
    lb = lb + vb[i] * vb[i]
  }

  if (la == 0 || lb == 0) {
    return 0
  }

  return 0.5 * d / Math.sqrt(la) / Math.sqrt(lb) + 0.5

}

function calVectorAngle(va, vb) {
  let d = 0
  let la = 0
  let lb = 0

  for (let i = 0; i < va.length; i++) {
    d = d + va[i] * vb[i]
    la = la + va[i] * va[i]
    lb = lb + vb[i] * vb[i]
  }

  if (la == 0 || lb == 0) {
    return 0
  }

  // console.log(d, la, lb)

  return Math.acos(d / Math.sqrt(la) / Math.sqrt(lb)) * 180 / Math.PI
}

Global.calVectorAngle = calVectorAngle

Global.calContentCosineSimilarity = calContentCosineSimilarity
