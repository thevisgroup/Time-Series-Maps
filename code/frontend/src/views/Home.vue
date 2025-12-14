<script setup>
import Day from "../components/Day.vue";
import Treemap from "../components/Treemap.vue";
import DatasetSelector from "../components/DatasetSelector.vue";

import * as d3 from "d3";
import { glucose_range } from "../utils/constants";

import { colormapIDC, colormapRainbow } from "../utils/colorPoint";

import { Legend } from "../utils/legend";

import { ref } from "vue";

import {
  FwbButton,
  FwbDropdown,
  FwbListGroup,
  FwbListGroupItem,
  FwbRadio,
  FwbToggle,
  FwbTooltip,
} from "flowbite-vue";
const color_picked = ref("black");
const dataset_picked = ref("1");

const color_options = ["black", "grey", "blue", "red"];
const colormap_options = ["IDC", "Rainbow"];
</script>

<script>
export default {
  data() {
    return {
      dataset_rendered: "1",
      colormap_picked: "IDC",
      show_curve: true,
    };
  },
  methods: {
    createLegend() {
      const colormap =
        this.colormap_picked === "IDC" ? colormapIDC : colormapRainbow;
      const legend = Legend(d3.scaleThreshold(glucose_range, colormap), {
        tickSize: 3,
      });
      const container = d3.select("#legend");
      container.selectAll("*").remove();
      container.append(() => legend);
    },
    handleDatasetChanged(newValue) {
      this.dataset_rendered = newValue;
    },
  },
  mounted() {
    this.createLegend();
  },
  watch: {
    colormap_picked() {
      this.createLegend();
    },
  },
};
</script>

<template>
  <div class="container mx-auto my-2">
    <div class="flex flex-row py-2">
      <div class="basis-3/12" id="options">
        <div class="grid grid-cols-2 gap-1">
          <div>
            <fwb-dropdown close-inside>
              <template #trigger>
                <fwb-button color="light">
                  <template #prefix>
                    <font-awesome-icon icon="palette" :color="color_picked" />
                  </template>
                  Color: {{ color_picked }}
                </fwb-button>
              </template>
              <fwb-list-group>
                <fwb-list-group-item
                  v-for="(option, index) in color_options"
                  :key="'color_' + index"
                  @click="color_picked = option"
                  style="cursor: pointer"
                  hover
                >
                  {{ option }}
                </fwb-list-group-item>
              </fwb-list-group>
            </fwb-dropdown>
          </div>
          <div>
            <fwb-dropdown close-inside>
              <template #trigger>
                <fwb-button color="light">
                  <template #prefix>
                    <font-awesome-icon icon="palette" />
                  </template>
                  Colormap: {{ colormap_picked }}
                </fwb-button>
              </template>
              <fwb-list-group>
                <fwb-list-group-item
                  v-for="(option, index) in colormap_options"
                  :key="'colormap_' + index"
                  @click="colormap_picked = option"
                  style="cursor: pointer"
                  hover
                >
                  {{ option }}
                </fwb-list-group-item>
              </fwb-list-group>
            </fwb-dropdown>
          </div>
          <div>
            <DatasetSelector
              :dataset_picked="dataset_picked"
              @datasetChanged="handleDatasetChanged"
            />
          </div>
          <div>
            <fwb-toggle
              v-model="show_curve"
              :label="(show_curve === true ? 'show' : 'hide') + ' curve'"
            />
          </div>
        </div>
      </div>
      <div class="basis-3/12" ref="tooltip">
        <div id="tooltip" class="flex gap-2 items-center"></div>
      </div>
      <div class="basis-5/12" id="legend"></div>
    </div>

    <div class="flex flex-row">
      <div class="basis-1/2 pr-2">
        <Treemap
          :width="900"
          :height="900"
          :color_picked="color_picked"
          :colormap_picked="colormap_picked"
          :dataset_rendered="dataset_rendered"
          :show_curve="show_curve"
        />
      </div>
      <div class="basis-1/2">
        <Day
          :width="900"
          :dataset_rendered="dataset_rendered"
          :colormap_picked="colormap_picked"
        />
      </div>
    </div>
  </div>
</template>
