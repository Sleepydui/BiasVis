<template>
  <div id="cluster_tree">
    <div id="tree_header">
    </div>
    <div id="tree_inner"> </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';

export default {
  name: 'ClusterTree',
  data() {
    return {
      value: 0,
      div_id: '#tree_inner',
      max_radius: 10
    }
  },
  computed: {
    ...mapGetters(['getTwoNewsMeida']),
  },

  mounted: function() {
    if (Global.alldata != undefined) {
      this.init()
    }
  },

  watch: {
    getTwoNewsMeida: function() {
      // this.drawOverview()
      this.init()
    }
  },

  methods: {
    init: function() {

      let self = this

      $(self.div_id).empty()

      let width = $(self.div_id).width(),
        height = $(self.div_id).height(),
        padding = { 'left': 10, 'top': 10, 'right': 10, 'bottom': 10 }


      this.max_radius = width * 0.10

      padding.left = this.max_radius + 5



      let view_width = Math.max(0, width - padding.left - padding.right),
        view_height = Math.max(0, height - padding.top - padding.bottom)


      this.view_width = view_width
      this.view_height = view_height


      let svg = d3.select(self.div_id).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', 'translate(' + (padding.left) + ',' + padding.top + ')')

      this.svg = svg

      // let tree_layout = d3.tree().size([view_height, view_width])

      let treeData = this.getOneTree()

      console.log('tree data', treeData)

      this.drawTree(treeData)


    },

    drawTree: function(treeData) {

      console.log('tree layout', treeData)
      let self = this
      let duration = 450
      let svg = this.svg

      let view_width = this.view_width,
        view_height = this.view_height


      let depth = view_width / 3


      let radiusScale = d3.scaleSqrt().domain([0, treeData.article_num]).range([0, self.max_radius])


      // treeData = {
      //   "name": "Top Level",
      //   "children": [{
      //       "name": "Level 2: A",
      //       "children": [
      //         { "name": "Son of A" },
      //         { "name": "Daughter of A" }
      //       ]
      //     },
      //     { "name": "Level 2: B" }
      //   ]
      // };

      // declares a tree layout and assigns the size
      let treemap = d3.tree().size([view_height, view_width])

      // Assigns parent, children, height, depth
      let root = d3.hierarchy(treeData, function(d) { return d.children; })
      root.x0 = view_height / 2
      root.y0 = 0


      // Collapse after the second level
      root.children.forEach(collapse)

      update(root)

      // Collapse the node and all it's children
      function collapse(d) {
        if (d.children) {
          d._children = d.children
          d._children.forEach(collapse)
          d.children = null
        }
      }

      function update(source) {

        // Assigns the x and y position for the nodes
        let treeData = treemap(root)

        // Compute the new tree layout.
        let nodes = treeData.descendants(),
          links = treeData.descendants().slice(1)

        // Normalize for fixed-depth.
        nodes.forEach(function(d) { d.y = d.depth * depth })

        console.log('tree layout data', nodes)
        // ****************** Nodes section ***************************

        // Update the nodes...
        let node = svg.selectAll('g.node')
          .data(nodes, function(d) { return d.id });

        // Enter any new modes at the parent's previous position.
        var nodeEnter = node.enter().append('g')
          .attr('class', 'node')
          .attr("transform", function(d) {
            return "translate(" + source.y0 + "," + source.x0 + ")";
          })
          .on('click', click)

        // Add Circle for the nodes
        nodeEnter.append('circle')
          .attr('class', 'node')
          .attr('r', 1e-6)
          .style("fill", function(d) {
            return Global.divergingColor(d.data.source1_num / d.data.article_num)
          })
          .style("stroke", "#333333")
          .style("stroke-width", d => {
            return d._children ? "2px" : "0px"
          })

        // Add labels for the nodes
        // nodeEnter.append('text')
        //   .attr("dy", ".35em")
        //   .attr("x", function(d) {
        //     return d.children || d._children ? -13 : 13;
        //   })
        //   .attr("text-anchor", function(d) {
        //     return d.children || d._children ? "end" : "start";
        //   })
        //   .text(function(d) { return d.data.name; });

        // UPDATE
        let nodeUpdate = nodeEnter.merge(node);

        // Transition to the proper position for the node
        nodeUpdate.transition()
          .duration(duration)
          .attr("transform", function(d) {
            return "translate(" + d.y + "," + d.x + ")";
          });

        // Update the node attributes and style
        nodeUpdate.select('circle.node')
          .attr('r', d => {
            return radiusScale(d.data.article_num)
          })
          .style("fill", function(d) {
            return Global.divergingColor(d.data.source1_num / d.data.article_num)
            // return d._children ? "lightsteelblue" : "#fff"
          })
          .style("stroke-width", d => {
            return d._children ? "2px" : "0px"
          })
          .attr('cursor', 'pointer')


        // Remove any exiting nodes
        let nodeExit = node.exit().transition()
          .duration(duration)
          .attr("transform", function(d) {
            return "translate(" + source.y + "," + source.x + ")";
          })
          .remove();

        // On exit reduce the node circles size to 0
        nodeExit.select('circle')
          .attr('r', 1e-6);

        // // On exit reduce the opacity of text labels
        // nodeExit.select('text')
        //   .style('fill-opacity', 1e-6);

        // ****************** links section ***************************

        // Update the links...
        let link = svg.selectAll('path.link')
          .data(links, function(d) { return d.id; })

        // Enter any new links at the parent's previous position.
        let linkEnter = link.enter().insert('path', "g")
          .attr("class", "link")
          .attr('d', function(d) {
            var o = { x: source.x0, y: source.y0 }
            return diagonal(o, o)
          })
          .attr('fill', 'none')

        // UPDATE
        let linkUpdate = linkEnter.merge(link)

        // Transition back to the parent element position
        linkUpdate.transition()
          .duration(duration)
          .attr('d', function(d) { return diagonal(d, d.parent) })

        // Remove any exiting links
        let linkExit = link.exit().transition()
          .duration(duration)
          .attr('d', function(d) {
            var o = { x: source.x, y: source.y }
            return diagonal(o, o)
          })
          .remove()

        // Store the old positions for transition.
        nodes.forEach(function(d) {
          d.x0 = d.x;
          d.y0 = d.y;
        });

        // Creates a curved (diagonal) path from parent to the child nodes
        function diagonal(s, d) {

          let path = `M ${s.y} ${s.x}
            C ${(s.y + d.y) / 2} ${s.x},
              ${(s.y + d.y) / 2} ${d.x},
              ${d.y} ${d.x}`

          return path
        }

        // Toggle children on click.
        function click(d) {
          if (d.children) {
            d._children = d.children;
            d.children = null;
          } else {
            d.children = d._children;
            d._children = null;
          }
          update(d)
        }
      }

    },

    getOneTree: function() {
      let rut = {
        article_num: 0,
        children: [],
        id: -1,
        name: -1,
        source1_num: 0,
        source2_num: 0
      }

      for (let i = 0; i < Global.countryHierarchies.length; i++) {
        let h = Global.countryHierarchies[i]

        rut['article_num'] += h['article_num']
        rut['source1_num'] += h['source1_num']
        rut['source2_num'] += h['source2_num']

        for (let child of h['children']) {
          rut['children'].push(child)
        }
      }

      return rut
    }
  }
}

</script>
<style>
#tree_inner {
  position: absolute;
  width: 100%;
  height: 100%;
}

.link {
  fill: none;
  stroke: #ccc;
  stroke-width: 2px;
}

.node circle {
  /*fill: #fff;*/
  /*stroke: steelblue;*/
  /*stroke-width: 3px;*/
}

.node text {
  font: 12px sans-serif;
}

</style>
