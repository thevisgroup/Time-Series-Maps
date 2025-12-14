<script setup>
import * as d3 from "d3";
import { DateTime } from "luxon";

import {
  getColorBand,
  colormapIDC,
  colormapRainbow,
} from "../utils/colorPoint.js";
import {
  rect_size,
  rect_gap,
  glucose_min,
  glucose_max,
} from "../utils/constants.js";

defineProps({
  dataset_rendered: {
    type: String,
    required: true,
  },
  colormap_picked: {
    type: String,
    required: true,
  },
  width: Number,
});
</script>

<script>
export default {
  data() {
    return {
      data_loaded: null,
      year: 2017,
      colormap: this.colormap_picked === "IDC" ? colormapIDC : colormapRainbow,
    };
  },

  watch: {
    dataset_rendered(newVal, oldVal) {
      if (newVal !== oldVal) {
        if (newVal === "1") {
          this.year = 2017;
        } else {
          this.year = 2022;
        }
        this.loadData();
      }
    },
    colormap_picked(newValue, oldValue) {
      if (newValue !== oldValue) {
        this.colormap = newValue === "IDC" ? colormapIDC : colormapRainbow;
        this.loadData();
      }
    },
  },
  methods: {
    initView() {
      const __VM = this;
      __VM.clearView();
      const margin = { top: 30 },
        width = __VM.$props.width;

      const data = __VM.data_loaded;
      const height = Object.keys(data).length * (rect_size * rect_gap);

      const svg = d3
        .select(__VM.$refs.day)
        .attr("viewBox", [0, -margin.top, width, height + margin.top])
        .attr("width", width)
        .attr("height", height + margin.top)
        .attr("style", "max-width: 100%; height: auto;");

      const tooltip = d3.select("#tooltip");

      const mouseover = (event, d) => {
        tooltip.style("visibility", "visible");
      };

      const mouseleave = (event, d) => {
        tooltip.style("visibility", "hidden");
      };

      const mousemove = (day, hour) => {
        tooltip.selectAll("*").remove();

        const container = tooltip.append("div").attr("class", "col-span-2");

        container.append("div").text(`Date: ${day}`);
        container.append("div").text(`Time: ${hour}`);
      };

      const defs = svg.append("defs");

      const gradient = defs
        .append("linearGradient")
        .attr("id", "line-gradient")
        .attr("gradientUnits", "userSpaceOnUse")
        .attr("x1", "0%")
        .attr("y1", "0%")
        .attr("x2", "100%")
        .attr("y2", "0%");
      gradient.append("stop").attr("offset", "0%").attr("stop-color", "blue"); // Start color
      gradient.append("stop").attr("offset", "100%").attr("stop-color", "red"); // End color

      let i = 0;

      for (const day in data) {
        const row = svg.append("g").attr("id", `row-${day}`);

        const data_loaded = data[day].sort(
          (a, b) => parseInt(a.hour, 10) - parseInt(b.hour, 10)
        );

        // draw 24 rectangles for each hour of the day
        for (let j = 0; j < 24; j++) {
          const hour_data = data_loaded.find((d) => d.hour === j);

          if (!hour_data) {
            continue;
          }

          if (hour_data.data.length < 2) {
            continue;
          }

          const column = row.append("g").attr("id", `column-${day}_${j}`);

          const rect_x = j * rect_size;
          const rect_y = i * rect_size * rect_gap;

          // add the rect with the color
          const rect = column
            .append("rect")
            .attr("id", `rect-${day}_${j}`)
            .attr("class", "day-view-rect")
            .attr("width", rect_size)
            .attr("height", rect_size)
            .style("stroke", "black")
            .style("stroke-width", 0.5)
            .attr("x", rect_x)
            .attr("y", rect_y)
            .attr("fill", (d) => {
              // FIXME: what to show when there are 2 extreme values? max and min who takes precedence?
              return getColorBand(
                __VM.colormap_picked,
                hour_data.average_value
              );
            })
            .append("title")
            .text(`${day} ${j}:00 - ${j}:59`);

          // add concentric rectangles for each category
          const { categories_count } = hour_data;

          Object.entries(categories_count)
            .sort((a, b) => b[1] - a[1])
            .forEach(([key, count], index) => {
              let p_size;
              if (index === 0) {
                p_size = rect_size;
              } else {
                // * 0.5 here to make the inner rectangle smaller
                const ratio = count / hour_data.data.length;

                p_size = Math.min(rect_size, rect_size * ratio);
              }

              column
                .append("rect")
                .attr("width", p_size)
                .attr("height", p_size)
                .attr("x", rect_x + (rect_size - p_size) / 2)
                .attr("y", rect_y + (rect_size - p_size) / 2)
                .attr(
                  "fill",
                  {
                    dangerously_low: __VM.colormap[0],
                    very_low: __VM.colormap[1],
                    low: __VM.colormap[2],
                    in_range: __VM.colormap[3],
                    high: __VM.colormap[4],
                    very_high: __VM.colormap[5],
                    dangerously_high: __VM.colormap[6],
                  }[key] || "black"
                )
                .attr("class", key + " day-view-rect");
            });

          // add a ghost layer on top of the rect, so that the tooltip can be triggered
          column
            .append("rect")
            .attr("class", "day-view-rect-ghost-layer")
            .attr("width", rect_size)
            .attr("height", rect_size)
            .attr("opacity", 0)
            .attr("x", rect_x)
            .attr("y", rect_y)
            .on("mousemove", (d) => {
              mousemove(day, `${j}:00 - ${j}:59`);
            })
            .on("mouseleave", mouseleave)
            .on("mouseover", mouseover);

          const hour = DateTime.fromISO(`${__VM.year}-${day}`).plus({
            hours: i,
          });
          const hour_plus = hour.plus({ hours: 1 });

          const x = d3
            .scaleTime()
            .domain([hour.toSeconds() * 1000, hour_plus.toSeconds() * 1000])
            .range([0, rect_size]);

          const y = d3
            .scaleLinear()
            .domain([glucose_min, glucose_max])
            .range([rect_size, 0]);

          const line_chart = column
            .append("g")
            .attr(
              "transform",
              "translate(" +
                i * rect_size +
                "," +
                i * rect_size * rect_gap +
                ")"
            );

          line_chart.append("defs");

          const line = d3
            .line()
            .curve(d3.curveBasis)
            .x((d) => x(Date.parse(d.time_str)))
            .y((d) => y(d.glucoseReading));

          // plot the line
          line_chart
            .append("path")
            .attr("class", "day_view_line_chart")
            .datum(hour_data.data)
            .attr("fill", "none")
            .attr("stroke", "black")
            .attr("stroke-width", 3)
            .attr("d", (d) => line(d));

          // line_chart
          //   .append("path")
          //   .datum(hour_data.data)
          //   .attr("d", (d) => {
          //     let result = line(d);

          //     const h = rect_size;
          //     const lineValues = result.slice(1);
          //     const splitedValues = lineValues.split(",");

          //     return `M0,${h},${lineValues},l0,${
          //       h - splitedValues[splitedValues.length - 1]
          //     }`;
          //   })
          //   .attr("fill", "url(#gradient)");

          // line_chart.call(createGradient);
        }
        i++;
      }
    },
    clearView() {
      d3.select(this.$refs.day).selectAll("*").remove();
    },
    async loadData() {
      this.data_loaded = await d3.json(
        `../../dataset/${this.dataset_rendered}/reading_by_hour.json`
      );
      this.initView();
    },
  },
  async mounted() {
    await this.loadData();
  },
};
</script>

<template>
  <div class="scrollable-div">
    <svg ref="day"></svg>
  </div>
</template>

<style scoped>
.scrollable-div {
  height: 780px;
  overflow-y: scroll;
  position: fixed;
}
</style>
