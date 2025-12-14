<script setup>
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
      dataset_rendered: "1",
      path: "",
      name: "",
    };
  },
  created() {
    this.datasetChange(this.dataset_picked);
  },
  methods: {
    datasetChange(dataset) {
      this.path =
        this.$props.query === "true"
          ? `dataset/${dataset}/SharpChanges/rise/`
          : `dataset/${dataset}/SharpChanges/fall/`;
      this.name = this.$props.query === "true" ? "Sharp Rise" : "Sharp Fall";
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
    <div class="grid grid-cols-2">
      <Matrix
        width="850"
        height="700"
        :key="path + 'monotonic_'"
        :type="path + 'monotonic_'"
        :title="'Monotonic ' + name"
      />
      <Matrix
        width="850"
        height="700"
        :key="path + 'non-monotonic_'"
        :type="path + 'non-monotonic_'"
        :title="'Non-monotonic ' + name"
      />
    </div>
  </div>
</template>
