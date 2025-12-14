<script setup>
import Bar from "../components/Bar.vue";
import DatasetSelector from "../components/DatasetSelector.vue";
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
      this.path = `dataset/${dataset}/ThresholdEvents/`;
    },
    handleDatasetChanged(newValue) {
      this.datasetChange(newValue);
    },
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
    <div>
      <Bar
        :width="1200"
        :height="800"
        :key="path"
        :type="path"
        title="Threshold Events"
      />
    </div>
  </div>
</template>
