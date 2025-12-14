<template>
  <div>
    <fwb-dropdown close-inside>
      <template #trigger>
        <fwb-button>
          <template #prefix>
            <font-awesome-icon icon="database" />
          </template>
          Dataset: {{ dataset_picked }}
        </fwb-button>
      </template>
      <fwb-list-group>
        <fwb-list-group-item
          v-for="(option, index) in ['1', '2']"
          :key="index"
          @click="dataset_picked = option"
          style="cursor: pointer"
          hover
        >
          {{ option }}
        </fwb-list-group-item>
      </fwb-list-group>
    </fwb-dropdown>
  </div>
</template>

<script setup>
import {
  FwbButton,
  FwbDropdown,
  FwbListGroup,
  FwbListGroupItem,
} from "flowbite-vue";

defineProps({
  dataset_picked: {
    type: String,
    required: true,
  },
});
</script>

<script>
export default {
  props: {
    dataset_picked: String,
  },
  watch: {
    dataset_picked(newValue) {
      this.$emit("datasetChanged", newValue);
    },
  },
};
</script>
