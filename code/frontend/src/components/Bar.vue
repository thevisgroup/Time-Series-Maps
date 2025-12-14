<script setup>
import * as d3 from "d3";
import { Swatches } from "../utils/legend";

defineProps({
  width: Number,
  height: Number,
  type: String,
  title: String,
  x_label: String,
  y_label: String,
});
</script>

<script>
export default {
  data() {
    return {
      pattern_data: d3.json(`../../${this.$props.type}patterns.json`),
      bar_data: d3.csv(`../../${this.$props.type}matrix.csv`),
    };
  },
  methods: {
    createBar() {
      const __VM = this;

      const margin = { top: 80, right: 50, bottom: 50, left: 100 },
        width = __VM.$props.width - margin.left - margin.right,
        height = __VM.$props.height - margin.top - margin.bottom;

      const svg = d3
        .select(__VM.$refs.bar)
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform", "translate(" + margin.left + "," + margin.top + ")");

      __VM.bar_data
        .then((data) => {
          const processedData = data.map((d) => ({
            x: +d.x,
            direction: d.y,
            count: +d.count,
          }));

          const fx = d3
            .scaleBand()
            .domain(new Set(processedData.map((d) => d.x)))
            .rangeRound([margin.left, width - margin.right])
            .paddingInner(0.1);

          const group = new Set(processedData.map((d) => d.direction));

          const x = d3
            .scaleBand()
            .domain(group)
            .rangeRound([0, fx.bandwidth()])
            .padding(0.05);

          const color = d3
            .scaleOrdinal()
            .domain(group)
            .range([d3.schemeTableau10[0], d3.schemeTableau10[1]])
            .unknown("#ccc");

          const y = d3
            .scaleLinear()
            .domain([0, d3.max(processedData, (d) => d.count)])
            .nice()
            .rangeRound([height - margin.bottom, margin.top]);

          // A function to format the value in the tooltip.
          const formatValue = (x) =>
            isNaN(x) ? "N/A" : x.toLocaleString("en");

          // Append a group for each range, and a rect for each age.
          svg
            .append("g")
            .selectAll()
            .data(d3.group(processedData, (d) => d.x))
            .join("g")
            .attr("transform", ([x]) => `translate(${fx(x)},0)`)
            .selectAll()
            .data(([, d]) => d)
            .join("rect")
            .attr("x", (d) => x(d.direction))
            .attr("y", (d) => y(d.count))
            .attr("width", x.bandwidth())
            .attr("height", (d) => y(0) - y(d.count))
            .attr("fill", (d) => color(d.direction));

          // Append the horizontal axis.
          svg
            .append("g")
            .attr("transform", `translate(0,${height - margin.bottom})`)
            .call(d3.axisBottom(fx).tickSizeOuter(0))
            .call((g) => g.selectAll(".domain").remove());
          svg
            .append("text")
            .attr("x", -height / 1.5)
            .attr("y", 50)
            .attr("transform", "rotate(-90)")
            .style("font-size", 25)
            .text("Event Occurrence");

          // Append the vertical axis.
          svg
            .append("g")
            .style("font-size", 16)
            .attr("transform", `translate(${margin.left},0)`)
            .call(d3.axisLeft(y).ticks(null, "s"))
            .call((g) => g.selectAll(".domain").remove());

          svg
            .append("text")
            .attr("x", width / 2)
            .attr("y", height)
            .attr("text-anchor", "middle")
            .style("font-size", 25)
            .text("Glucose Threshold");

          __VM.createLegend();
        })
        .catch(function (err) {
          throw err;
        });
    },
    createLegend() {
      const legend = Swatches(
        d3.scaleOrdinal(["Ascent", "Descent"], d3.schemeCategory10)
      );

      const container = d3.select(this.$refs.legend);
      container.append(() => legend);
    },
  },
  async mounted() {
    await this.pattern_data;
    await this.bar_data;
    this.createBar();
  },
};
</script>

<template>
  <div class="my-8">
    <div ref="legend"></div>
    <svg ref="bar" view-box="0 0 1500 600"></svg>
    <div ref="tooltip"></div>
    <div ref="pattern_row" class="grid grid-cols-[repeat(5,150px)]"></div>
  </div>
</template>

<style scoped></style>
