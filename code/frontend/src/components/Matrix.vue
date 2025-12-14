<script setup>
import * as d3 from "d3";
import { DateTime } from "luxon";

import {
  colormapBlueHue,
  colormapRainbow,
  getColorBand,
} from "../utils/colorPoint";
import { glucose_range, glucose_min, glucose_max } from "../utils/constants";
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
      matrix_data: d3.csv(`../../${this.$props.type}matrix.csv`),
    };
  },
  methods: {
    createMatrix() {
      const __VM = this;

      const margin = { top: 150, right: 100, bottom: 100, left: 150 },
        width = __VM.$props.width - margin.left - margin.right,
        height = __VM.$props.height - margin.top - margin.bottom;

      const svg = d3
        .select(__VM.$refs.matrix)
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform", "translate(" + margin.left + "," + margin.top + ")");

      __VM.matrix_data
        .then((data) => {
          // print total count of events
          __VM.totalCount = d3.sum(data, d => Number(d.count));

          console.log(__VM.title, "Total count:", __VM.totalCount);

          const countDomain = d3.extent(
            d3.map(data, function (d) {
              return Number(d.count);
            })
          );

          const color = d3.scaleSequential(countDomain, d3.interpolateBlues);

          const xDomain = d3.map(data, function (d) {
            return d.x;
          });
          const yDomain = d3.map(data, function (d) {
            return d.y;
          });

          const x = d3
            .scaleBand()
            .range([0, width])
            .domain(xDomain)
            .padding(0.05);
          svg
            .append("g")
            .style("font-size", 20)
            .attr("transform", "translate(0," + height + ")")
            .call(d3.axisBottom(x).tickSize(0))
            .select(".domain")
            .remove();

          svg
            .append("text")
            .attr("x", -height / 1.3)
            .attr("y", -margin.left / 1.3)
            .attr("transform", "rotate(-90)")
            .style("font-size", 20)
            .text(
              __VM.title === "Threshold Events"
                ? "Event Direction"
                : "Changes in Reading (%)"
            );

          svg
            .append("text")
            .attr("x", width / 2)
            .attr("y", height + margin.bottom - 5)
            .attr("text-anchor", "middle")
            .style("font-size", 20)
            .text("Duration of Event (minutes)");

          const y = d3
            .scaleBand()
            .range([height, 0])
            .domain(yDomain)
            .padding(0.05);

          svg
            .append("g")
            .style("font-size", 20)
            .call(d3.axisLeft(y).tickSize(0))
            .select(".domain")
            .remove();

          const tooltip = d3
            .select(__VM.$refs.tooltip)
            .append("div")
            .style("opacity", 0)
            .attr("class", "tooltip mx-2")
            .style("background-color", "white")
            .style("border", "solid")
            .style("border-width", "2px")
            .style("border-radius", "5px")
            .style("padding", "5px");

          const mouseover = (e) => {
            // tooltip.style("opacity", 1);
            d3.select(e.currentTarget)
              .style("stroke", "black")
              .style("opacity", 1);

            // d3.select(e.currentTarget.parentNode)
            //   .append("text")
            //   .attr(
            //     "x",
            //     Number(e.currentTarget.getAttribute("x")) + x.bandwidth() / 2.5
            //   )
            //   .attr(
            //     "y",
            //     Number(e.currentTarget.getAttribute("y")) + y.bandwidth() / 1.5
            //   )
            //   .text("hello");
          };
          const mousemove = (event, d) => {
            tooltip
              .html(d.count)
              .style("left", event.pageX + 70 + "px")
              .style("top", event.pageY + "px");
          };
          const mouseleave = (e) => {
            // tooltip.style("opacity", 0);
            d3.select(e.currentTarget)
              .style("stroke", "none")
              .style("opacity", 1);
          };

          const click = (e, d) => {
            __VM.createPatternRow(Number(d["x_i"]), Number(d["y_i"]));
            // d3.select(e.currentTarget)
            //   .style("stroke", "none")
            //   .style("opacity", 0.8);
          };

          const g_layer = svg
            .selectAll()
            .data(data)
            .enter()
            .append("g")
            .on("mouseover", mouseover)
            // .on("mousemove", mousemove)
            .on("mouseleave", mouseleave)
            .on("click", (e, d) => {
              click(e, d);
            });

          g_layer
            .append("rect")
            .attr("x", (d) => {
              return x(d.x);
            })
            .attr("y", (d) => {
              return y(d.y);
            })
            .attr("rx", 4)
            .attr("ry", 4)
            .attr("width", x.bandwidth())
            .attr("height", y.bandwidth())
            .style("fill", (d) => {
              if (d.count == 0) {
                return "#ffffff";
              }
              return color(Number(d.count));
            })
            .style("stroke-width", 4);
          // .style("opacity", 0.6);

          // text in the cell
          g_layer
            .append("text")
            .style("font-size", 25)
            .attr("x", (d) => x(d.x) + x.bandwidth() / 2)
            .attr("y", (d) => y(d.y) + y.bandwidth() / 2)
            .attr("text-anchor", "middle")
            .attr("dominant-baseline", "central")
            .text((d) => {
              return d.count > 0 ? d.count : "";
            })
            .attr("fill", (d) => {
              return d.count > countDomain[1] * 0.6 ? "white" : "black";
            });

          // Add title to graph
          svg
            .append("text")
            .attr("x", width / 2)
            .attr("y", -40)
            .attr("text-anchor", "middle")
            .style("font-size", 30)
            .text(__VM.$props.title);

          // Add subtitle to graph
          svg
            .append("text")
            .attr("x", 0)
            .attr("y", -20)
            .attr("text-anchor", "left")
            .style("font-size", "14px")
            .style("fill", "grey")
            .style("max-width", 400);
          // .text(
          //   "A short description of the take-away message of this chart."
          // );
        })
        .catch(function (err) {
          throw err;
        });
    },

    createPatternRow(x, y) {
      const __VM = this;

      d3.select(__VM.$refs.pattern_row).selectAll("svg").remove();

      __VM.pattern_data.then((data) => {
        data[y][x].forEach((pattern) => {
          __VM.createLineChart(pattern);
        });
      });
    },
    createLineChart(data) {
      const __VM = this;

      const margin = { top: 25, right: 5, bottom: 45, left: 25 },
        width = 150 - margin.left - margin.right,
        height = 150 - margin.top - margin.bottom;

      const svg = d3
        .select(__VM.$refs.pattern_row)
        .append("svg")
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform", "translate(" + margin.left + "," + margin.top + ")");

      data = data.time.map((d, i) => {
        return {
          time: DateTime.fromMillis(d / 1000000).toJSDate(),
          reading: data.reading[i],
        };
      });

      const x = d3
        .scaleTime()
        .domain(
          d3.extent(data, (d) => {
            return d.time;
          })
        )
        .range([0, width]);

      // svg
      //   .append("text")
      //   .attr("x", width / 2)
      //   .attr("y", height + margin.bottom - 5)
      //   .attr("text-anchor", "middle")
      //   .style("font-size", 12)
      //   .text("Time");

      svg
        .append("g")
        .attr("transform", "translate(0," + height + ")")
        .call(d3.axisBottom(x))
        .selectAll("text")
        .style("text-anchor", "end")
        .style("font-size", 8)
        .attr("dx", "-0.5em")
        .attr("dy", ".45em")
        .attr("transform", "rotate(-45)");

      const y = d3.scaleLinear().domain([0, 450]).range([height, 0]);

      svg.append("g").call(d3.axisLeft(y));

      // create multi-color background using glucose ranges
      let cumulativeHeight = 0;

      for (let i = 0; i < glucose_range.length; i++) {
        const range = glucose_range[i];
        const last_range = i > 0 ? glucose_range[i - 1] : 0;
        const isLast = i === glucose_range.length - 1;
        const h = isLast
          ? height - cumulativeHeight
          : ((range - last_range) / glucose_max) * height;
        const yy = height - cumulativeHeight - h;

        svg
          .append("rect")
          .attr("fill", getColorBand(colormapRainbow, range - 1))
          .attr("opacity", 0.6)
          .attr("width", width)
          .attr("height", h)
          .attr("y", yy)
          .attr("range", range);

        cumulativeHeight += h;
      }

      svg
        .append("path")
        .datum(data)
        .attr("fill", "none")
        .attr("stroke", "#ff7f0e")
        .attr("stroke-width", 1.5)
        .attr(
          "d",
          d3
            .line()
            .x((d) => x(d.time))
            .y((d) => y(d.reading))
        );

      let date = data.map((d) => {
        return DateTime.fromJSDate(d.time).toFormat("MM-dd");
      });

      date = [...new Set(date)];
      let title = date[0];
      if (date.length > 1) {
        title += " to " + date[1];
      }

      svg
        .append("g")
        .append("text")
        .text(title)
        .attr("x", width / 3)
        .attr("y", -10)
        .style("font-size", 10);
    },
  },
  async mounted() {
    await this.pattern_data;
    await this.matrix_data;
    this.createMatrix();
  },
};
</script>

<template>
  <div class="my-8">
    <svg ref="matrix" view-box="0 0 1500 600"></svg>
    <div ref="pattern_row" class="grid grid-cols-[repeat(5,150px)]"></div>
  </div>
</template>

<style scoped></style>