function findMinimumSpanningTree(graph) {
  const sortedEdges = graph.edges.sort((a, b) => a.weight - b.weight); // sort edges by weight
  const vertexSet = new DisjointSet(graph.vertices); // initialize disjoint set with each vertex in its own set
  const mstEdges = [];

  for (let i = 0; i < sortedEdges.length && mstEdges.length < graph.vertices.length - 1; i++) {
    const { source, target, weight } = sortedEdges[i];
    const sourceSet = vertexSet.find(source);
    const targetSet = vertexSet.find(target);
    if (sourceSet !== targetSet) { // edge doesn't form a cycle
      mstEdges.push({ source, target, weight });
      vertexSet.union(sourceSet, targetSet);
    }
  }

  return mstEdges;
}

class DisjointSet {
  constructor(vertices) {
    this.parent = {};
    vertices.forEach(vertex => {
      this.parent[vertex] = vertex;
    });
  }

  find(vertex) {
    if (this.parent[vertex] === vertex) {
      return vertex;
    }
    return this.find(this.parent[vertex]);
  }

  union(setA, setB) {
    this.parent[setA] = setB;
  }
}

export {
  findMinimumSpanningTree
}
