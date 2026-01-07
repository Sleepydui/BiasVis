<template>
  <div class="list_entity_view" :style="{ 'position': 'absolute', 'width': array_info['style'].width + 'px', 'height': array_info['style'].height + 'px', 'top': array_info['style'].top + 'px', 'left': array_info['style'].left + 'px'}">
    <div class="list_entity_view_header">
      <div style="position: absolute; width:30%; left: 10px; top: 2px; color:black; text-align: left"> {{ array_info['type'].split('_')[0] }}</div>
      <!--       <div style="position: absolute; width:20%; left: 50%; top: 2px; color:black">
        <span style="border: 1px solid rgb(220, 220, 220); border-radius: 2px; padding: 1px;">
          <select id='setShowNumber' style="border: none; outline: none;
-webkit-tap-highlight-color: rgba(0,0,0,0);">
            <option value="20" selected="selected"> 20 </option>
            <option value="50"> 50 </option>
            <option value="100"> 100 </option>
          </select>
        </span>
      </div> -->
    </div>
    <div class="list_entity_view_inner">
      <EntityRow v-for="(entity_info, index) in entity_array" :entity_info='entity_info' :key="entity_info['id']"> </EntityRow>
    </div>
  </div>
</template>
<script>
import { mapGetters } from 'vuex';
import EntityRow from './EntityRow.vue'

export default {
  name: 'EachTypeCompare',
  props: ['array_info'],
  components: { EntityRow },
  data() {
    return {
      'entity_array': [],
      'shown_number': 20
    }
  },

  computed: {
    ...mapGetters(['sortEntity']),
  },

  mounted: function() {

    let self = this


    if (Global.hTree != undefined) {
      // this.drawOverview()
      let entity_array = this.array_info['array'].slice(0, this.shown_number)
      let type = this.array_info['type']

      let f_max_entity_frequency = this.array_info['f_max_entity_frequency'],
        m_max_entity_frequency = this.array_info['m_max_entity_frequency']

      entity_array.forEach((d, i) => {
        // d['style'] = { 'width': self.array_info['style'].width, 'height': self.array_info['style'].height * 0.07 }
        d['style'] = { 'width': self.array_info['style'].width, 'height': 28 }
        d['id'] = self.array_info['type'] + '_' + i + Math.floor(Math.random() * 100000000)
        d['type'] = type
        d['f_max_entity_frequency'] = f_max_entity_frequency
        d['m_max_entity_frequency'] = m_max_entity_frequency
      })

      this.entity_array = entity_array

    }
  },

  watch: {
    sortEntity: function() {
      if (Global.entitySortBy == 'all') {
        this.entity_array.sort((a, b) => {
          return (b['f_source1num'] + b['f_source2num']) - (a['f_source1num'] + a['f_source2num'])
        })
      } else {
        if (Global.entitySortBy == Global.source1) {
          this.entity_array.sort((a, b) => {
            return b['f_source1num'] - a['f_source1num']
          })
        } else {
          this.entity_array.sort((a, b) => {
            return b['f_source2num'] - a['f_source2num']
          })
        }
      }
    }
  },
  methods: {

    go: function() {

    }

  }
}

</script>
<style>
.list_entity_view {
  position: absolute;
  ;
  top: 30px;
  /*box-shadow: 0 4px 29px 2px rgba(0, 0, 0, 0.16);*/
}

.list_entity_view_header {
  border: 1px solid #eee;
  border-radius: 3px;
  font-size: 0.8rem;
  line-height: 24px;
  height: 26px;
  /*border-bottom: 0.5px solid #0c233e; */
  font-family: Roboto-Regular;
  margin-bottom: 5px;
}

.list_entity_view_inner {
  position: absolute;
  top: 30px;
  width: 100%;
  bottom: 30px;
  overflow-x: hidden;
  border-left: 1px solid #eee;
  overflow-y: auto;
  scrollbar-width: thin;
}

</style>
