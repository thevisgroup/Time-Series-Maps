<script setup>
import * as d3 from "d3";
import { Legend } from "../utils/legend";
import Matrix from "../components/Matrix.vue";
import DatasetSelector from "../components/DatasetSelector.vue";

defineProps({
  query: String,
});
</script>

<script>
export default {
  data() {
    return {
      dataset_picked: "1",
      path: "",
    };
  },
  created() {
    this.datasetChange(this.dataset_picked);
  },
  methods: {
    datasetChange(dataset) {
      this.path = `dataset/${dataset}/Bell/`;
    },
    handleDatasetChanged(newValue) {
      this.datasetChange(newValue);
    },
    createLegend() {
      const __VM = this;

      const legend = Legend(d3.scaleSequential([0, 1], d3.interpolateBlues), {
        title: "Event Count",
        ticks: 1,
      });

      const container = d3.select(this.$refs.legend);
      container.append(() => legend);
    },
  },
  async mounted() {
    this.createLegend();
  },
};
</script>

<template>
  <div class="container mx-auto my-4">
    <h1>
      <DatasetSelector
        :dataset_picked="dataset_picked"
        @datasetChanged="handleDatasetChanged"
      />
    </h1>

    <div ref="legend"></div>
    <div class="grid grid-cols-2">
      <Matrix
        width="750"
        height="600"
        :key="path"
        :type="path"
        title="Bell Curve"
      />
      <Matrix
        width="750"
        height="600"
        :key="path + 'reverse_'"
        :type="path + 'reverse_'"
        title="Reverse Bell Curve"
      />
    </div>
  </div>
</template>
