<script setup>
import * as d3 from "d3";
import { DateTime } from "luxon";

import {
  colormapIDC,
  colormapRainbow,
  getColorPoint,
  getColorBand,
} from "../utils/colorPoint";
import {
  rect_size,
  glucose_range,
  glucose_min,
  glucose_max,
  y_labels,
  x_labels,
  x_labels_bell_curve,
} from "../utils/constants";
import { createGradient } from "../utils/gradient";

defineProps({
  color_picked: {
    type: String,
    required: true,
  },
  colormap_picked: {
    type: String,
    required: true,
  },
  dataset_rendered: {
    type: String,
    required: true,
  },
  show_curve: {
    type: Boolean,
    required: true,
  },
  width: Number,
  height: Number,
});
</script>

<script>
export default {
  data() {
    return {
      data_loaded: null,
      colormap: this.colormap_picked === "IDC" ? colormapIDC : colormapRainbow,
    };
  },
  watch: {
    color_picked(newValue, oldValue) {
      if (newValue !== oldValue) {
        d3.selectAll(`.line_chart, .day_view_line_chart`).attr(
          "stroke",
          newValue
        );
      }
    },
    colormap_picked(newValue, oldValue) {
      if (newValue !== oldValue) {
        this.colormap = newValue === "IDC" ? colormapIDC : colormapRainbow;
        this.loadData();
      }
    },
    dataset_rendered(newValue, oldValue) {
      if (newValue !== oldValue) {
        this.resetAllViews();
        this.loadData();
      }
    },
    show_curve(newValue) {
      d3.selectAll(".line_chart").style(
        "visibility",
        newValue ? "visible" : "hidden"
      );
    },
  },
  methods: {
    initView() {
      const __VM = this;
      __VM.clearView();
      const margin = { top: 30 },
        width = __VM.$props.width,
        height = __VM.$props.height;

      function tile(node, x0, y0, x1, y1) {
        d3.treemapBinary(node, 0, 0, width, height);
        for (const child of node.children) {
          child.x0 = x0 + (child.x0 / width) * (x1 - x0);
          child.x1 = x0 + (child.x1 / width) * (x1 - x0);
          child.y0 = y0 + (child.y0 / height) * (y1 - y0);
          child.y1 = y0 + (child.y1 / height) * (y1 - y0);
        }
      }
      const treemapLayout = d3.treemap();
      const root = treemapLayout
        .size([width, height])
        .paddingOuter((d) => {
          if (d.data.name.startsWith("Parent")) return 6;
          return 0;
        })
        .paddingTop((d) => {
          if (d.data.name.startsWith("Parent")) return 0;
          return 18;
        })
        .paddingInner((d) => {
          if (d.data.name.startsWith("Parent")) return 2;
          return 0;
        })
        .tile(tile)(
        d3
          .hierarchy(__VM.data_loaded)
          .sum((d) => {
            return d.size;
          })
          .sort((a, b) => b.size - a.size)
      );

      // render a line in rect
      function createLineInRect(g, child = false, x, y) {
        const node = g
          .filter((d) => {
            return d.data.name.includes("Group") !== child;
          })
          .append("g");
        // required for gradient
        node.append("defs");
        // plot the line
        node
          .append("path")
          .attr("class", "line_chart")
          .attr("fill", "none")
          .attr("stroke", "black")
          .attr("stroke-width", 3)
          .attr("d", (d) => {
            let result;
            if (x && y) {
              result = __VM.renderDetailInTreemapNode(
                d,
                x(d.x1) - x(d.x0),
                y(d.y1) - y(d.y0)
              );
            } else {
              result = __VM.renderDetailInTreemapNode(
                d,
                d.x1 - d.x0,
                d.y1 - d.y0
              );
            }

            return result;
          });

        // plot the gradient
        node
          .append("path")
          .attr("class", "line_chart")
          .attr("d", (d) => {
            let height, result;
            if (x && y) {
              height = y(d.y1) - y(d.y0);
              result = __VM.renderDetailInTreemapNode(
                d,
                x(d.x1) - x(d.x0),
                height
              );
            } else {
              height = d.y1 - d.y0;
              result = __VM.renderDetailInTreemapNode(d, d.x1 - d.x0, height);
            }

            const h = Math.abs(height);

            const lineValues = result.slice(1);
            const splitedValues = lineValues.split(",");

            return `M0,${h},${lineValues},l0,${
              h - splitedValues[splitedValues.length - 1]
            }`;
          })
          .style("fill", "url(#gradient)");

        node.call(createGradient);
      }

      const svg = d3
        .select(__VM.$refs.treemap)
        .attr("viewBox", [0, -margin.top, width, height + margin.top])
        .attr("width", width)
        .attr("height", height + margin.top)
        .attr("style", "max-width: 100%; height: auto;")
        .style("font", "10px sans-serif");

      const x = d3.scaleLinear().rangeRound([0, width]);
      const y = d3.scaleLinear().rangeRound([0, height]);

      let group = svg.append("g").call(render, root);

      const tooltip = d3.select("#tooltip");

      function generateChildTreemap(data) {
        const svg = d3.select(__VM.$refs.treemap);

        svg.selectChild().remove();

        const childX = d3
          .scaleLinear()
          .rangeRound([0, width])
          .domain([data.x0, data.x1]);
        const childY = d3
          .scaleLinear()
          .rangeRound([0, height])
          .domain([data.y0, data.y1]);

        function renderChildren(group) {
          const node = group
            .selectAll("g")
            .data(d3.group(data, (d) => d.height))
            .join("g")
            .selectAll("g")
            .data((d) => d[1])
            .join("g")
            .attr(
              "transform",
              (d) => `translate(${childX(d.x0)},${childY(d.y0)})`
            );

          node
            .append("rect")
            .attr("stroke", "black")
            .attr("stroke-width", 1)
            .attr("width", (d) => {
              if (d.data.name.startsWith("Group")) {
                return 0;
              }
              return childX(d.x1) - childX(d.x0);
            })
            .attr("height", (d) => childY(d.y1) - childY(d.y0))
            .attr("fill", (d) => {
              if (d === data) {
                return "#fff";
              }
              if (d.depth < 3) {
                return "#ccc";
              }
              return getColorBand(__VM.colormap_picked, d.data.max, d.data.min);
            })
            .on("click", function (event, d) {
              __VM.initView(d);
              __VM.resetAllViews();
            });

          node
            .filter((d) => d.data.name.includes("Event"))
            .append("path")
            .attr("class", "line_chart")
            .attr("fill", "none")
            .attr("stroke", "black")
            .attr("stroke-width", 3)
            .attr("d", (d) => {
              const width = childX(d.x1) - childX(d.x0);
              const height = childY(d.y1) - childY(d.y0);

              if (width / height > 10) {
                return;
              }
              return __VM.renderDetailInTreemapNode(d, width, height);
            });

          const l2node = node.filter(
            (d) =>
              d !== root &&
              d.children &&
              !d.data.name.includes("Group") &&
              !d.data.name.includes("Parent")
          );

          l2node
            .append("text")
            .selectAll("tspan")
            .data((d) => {
              return d.data.name.split(/(?=[%])/g);
            })
            .join("tspan")
            .text((d) => d)
            .attr("y", "1em")
            .attr("x", "0.4em")
            .attr("font-size", 14)
            .attr("font-weight", "bold");
        }

        svg.append("g").call(renderChildren, data);
      }

      function render(group, root) {
        const mouseover = (event, d) => {
          tooltip.style("visibility", "visible");
        };

        const mouseleave = (event, d) => {
          // tooltip.style("visibility", "hidden");
        };

        const mousemove = (event, d) => {
          // x, y are the x, y position of the current node mapped in the matrix
          let { x, y } = d.data;

          const size = 50;

          // x_label is used to
          let x_label;

          // depending on the parent node, the x_label will be different
          if (d.parent.parent.data.name.includes("Curve")) {
            x_label = x_labels_bell_curve;
          } else {
            x_label = x_labels;
          }

          // get the actual x, y text values
          const current_y = y_labels[y];

          tooltip.selectAll("*").remove();

          tooltip
            .append("div")
            .attr("class", "first:w-46")
            .append("p")
            .html(
              `Magnitude Change(%): ${current_y} <br> Duration (minutes): ${
                d.data.children[0].size * 5
              }`
            );

          // tooltip.append("p").text(`Duration (minutes): ${x}`);

          // append the line chart in tooltip
          tooltip
            .append("svg")
            .attr("width", size)
            .attr("height", size)
            .append("path")
            .attr("class", "line_chart")
            .attr("fill", "none")
            .attr("stroke", "black")
            .attr("stroke-width", 3)
            .attr("d", __VM.renderDetailInTreemapNode(d, size, size));

          // format the data for bar chart, based on the x_label
          const bar_data = x_label.map((number, index) => {
            return { y: number, x: index };
          });

          const y_domain = d3
            .scaleLinear()
            .domain([0, x_label[x_label.length - 1]])
            .range([size, 0]);

          const x_domain = d3
            .scaleBand()
            .range([0, size])
            .domain(
              x_label.map((number, index) => {
                return index;
              })
            )
            .padding(0.2);

          // append the bar chart in tooltip
          tooltip
            .append("svg")
            .attr("width", size)
            .attr("height", size)
            .append("g")
            .attr("class", "duration_bar_chart")
            .selectAll("bar")
            .data(bar_data)
            .enter()
            .append("rect")
            .attr("x", (d) => {
              return x_domain(d.x);
            })
            .attr("y", (d) => {
              return y_domain(d.y);
            })
            .attr("width", x_domain.bandwidth())
            .attr("height", (d) => {
              return size - y_domain(d.y);
            })
            .attr("fill", (d) => {
              return d.y === x_label[x] ? "#69b3a2" : "#404080";
            });
        };

        let node = group
          .selectAll("g")
          .data(d3.group(root, (d) => d.height))
          .join("g")
          .selectAll("g")
          .data((d) => d[1])
          .join("g")
          .attr("transform", (d) => `translate(${d.x0},${d.y0})`);

        node
          .filter((d) => (d === root ? d.parent : d.children))
          .on("click", function (event, d) {
            generateChildTreemap(d);
          });

        node
          .filter((d) => (d === root ? d.parent : d.children))
          .filter((d) => d.data.name.includes("Group"))
          .attr("cursor", "pointer")
          .attr("class", "clickable_node")
          .attr("clicked", false)
          .on("click", function (event, d) {
            // reset all nodes
            if (d3.select(this).attr("clicked") === "true") {
              // reset clicked state of this node
              __VM.resetAllViews();
            }
            // highlight the clicked node
            else {
              // reset clicked state of the previous node
              d3.selectAll(`.clickable_node`)
                .attr("opacity", 1)
                .attr("clicked", false);

              d3.selectAll(`.clickable_node`).attr("opacity", 0.2);
              d3.select(this).attr("opacity", 1);
              d3.select(this).attr("clicked", true);

              if (d.data.name.includes("Group")) {
                __VM.createDetailView(d.data);
              }
            }

            generateChildTreemap(d);
          })
          .on("mousemove", mousemove)
          .on("mouseleave", mouseleave)
          .on("mouseover", mouseover);

        node
          .filter((d) => d.children && !d.data.name.startsWith("Parent"))
          .append("rect")
          .attr("stroke", "black")
          .attr("stroke-width", 1)
          .attr("width", (d) => d.x1 - d.x0)
          .attr("height", (d) => d.y1 - d.y0)
          .attr("fill", function (d) {
            if (d === root) {
              return "#fff";
            }

            if (d.data.name.startsWith("Group")) {
              const currentNode = d3.select(this.parentNode);
              const { size, categories_count } = d.data;
              const o_width = d.x1 - d.x0,
                o_height = d.y1 - d.y0;
              const baseSize = 0.02;

              // concentric rectangles
              Object.entries(categories_count)
                .sort((a, b) => b[1] - a[1])
                .forEach(([key, count], index) => {
                  let p_width, p_height;
                  if (index === 0) {
                    p_width = o_width;
                    p_height = o_height;
                  } else {
                    // * 0.5 here to make the inner rectangle smaller
                    const ratio = Math.max(
                      Math.min((count / size) * 0.5, 1),
                      baseSize
                    );
                    p_width =
                      Math.min(
                        o_width,
                        Math.max(o_width * ratio, o_width * baseSize)
                      ) * 3;
                    p_height =
                      Math.min(
                        o_height,
                        Math.max(o_height * ratio, o_height * baseSize)
                      ) * 3;
                  }

                  currentNode
                    .append("rect")
                    .attr("width", p_width)
                    .attr("height", p_height)
                    .attr("x", (o_width - p_width) / 2)
                    .attr("y", (o_height - p_height) / 2)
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
                    .attr("class", key);
                });

              return "#fff";
            }

            return "#ccc";
          });

        // add line in rect
        createLineInRect(node, false);

        node
          .filter((d) => d.data.name.includes("Group"))
          .append("text")
          .attr("y", (d) => (d.y1 - d.y0) / 2.5)
          .attr("x", (d) => (d.x1 - d.x0) / 2)
          .text((d) => d.data.size);

        node
          .filter(
            (d) =>
              d !== root &&
              d.children &&
              !d.data.name.includes("Group") &&
              !d.data.name.includes("Parent")
          )
          .append("text")
          .selectAll("tspan")
          .data((d) => {
            return d.data.name.split(/(?=[%])/g);
          })
          .join("tspan")
          .text((d) => d)
          .attr("y", "1em")
          .attr("x", "0.4em")
          .attr("font-size", 14)
          .attr("font-weight", "bold");
        // .attr("font-size", (d) =>
        //   d.nodes.length > 1000 ? "10px" : "1px"
        // );
      }
    },
    clearView() {
      d3.select(this.$refs.treemap).selectAll("*").remove();
    },
    resetAllViews() {
      d3.selectAll(`.clickable_node`).attr("opacity", 1).attr("clicked", false);

      d3.selectAll(`.clone`).remove();
      d3.selectAll(`.day-view-rect`).attr("opacity", 1);
      d3.select(this.$refs.detail_view).selectAll("svg").remove();
    },
    renderDetailInTreemapNode(d, width, height) {
      let lineData;

      lineData = d.data.children ? d.data.children[0].data : d.data.data;

      const x = d3
        .scaleTime()
        .domain(
          d3.extent(lineData, function (d) {
            return Date.parse(d.time);
          })
        )
        .range([0, width]);

      const y = d3
        .scaleLinear()
        .domain([
          d3.min(lineData, function (d) {
            return +d.reading;
          }) * 1,
          d3.max(lineData, function (d) {
            return +d.reading;
          }) * 1.05,
        ])
        .range([height, 0]);

      return d3
        .line()
        .curve(d3.curveBasis)
        .x(function (d) {
          return x(Date.parse(d.time));
        })
        .y(function (d) {
          return y(d.reading);
        })(lineData);
    },
    calculateColorPoints(data) {
      data = data.data.data;

      return data
        .map((r) => getColorPoint(r.reading))
        .reduce((a, b) => a + b, 0);
    },
    createDetailView(data) {
      const __VM = this;

      d3.select(__VM.$refs.detail_view).selectAll("svg").remove();

      d3.selectAll(`.day-view-rect`).attr("opacity", 0.2);
      d3.selectAll(`.clone`).remove();

      data.children
        .sort((a, b) => new Date(a.data[0].time) - new Date(b.data[0].time))
        .forEach((pattern, i) => {
          __VM.createDetailViewRow(pattern.data, i % 10 === 0);
        });
    },
    createDetailViewRow(data, isFirst) {
      const __VM = this;

      const margin = { top: 25, right: 0, bottom: 45, left: 25 },
        width = 150 - margin.left - margin.right,
        height = 150 - margin.top - margin.bottom;

      const svg = d3
        .select(__VM.$refs.detail_view)
        .append("svg")
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform", "translate(" + margin.left + "," + margin.top + ")");

      const x = d3
        .scaleTime()
        .domain(
          d3.extent(data, (d) => {
            return DateTime.fromISO(d.time).toMillis();
          })
        )
        .rangeRound([0, width]);

      const y = d3
        .scaleLinear()
        .domain([
          glucose_min,
          glucose_max,
          // d3.max(data, function (d) {
          //   return +d.reading;
          // }),
        ])
        .rangeRound([height, 0]);

      // svg
      //   .append("text")
      //   .attr("x", width / 2)
      //   .attr("y", height + margin.bottom - 5)
      //   .attr("text-anchor", "middle")
      //   .style("font-size", 12)
      //   .text("Time");

      // add title
      let date = data.map((d) => {
        return DateTime.fromISO(d.time).toFormat("MM-dd");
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

      svg
        .append("g")
        .attr("transform", "translate(0," + height + ")")
        .call(d3.axisBottom(x).ticks(5))
        .selectAll("text")
        .style("text-anchor", "end")
        .style("font-size", 10)
        .attr("dx", "-0.5em")
        .attr("dy", ".45em")
        .attr("transform", "rotate(-45)");

      const g = svg.append("g").attr("class", "detail-view");

      // only draw the y axis for the first child in the row
      if (isFirst) {
        g.call(d3.axisLeft(y)).selectAll("text").attr("dx", "0.2em");
      }

      let detail_view_rect_list = data.map((d) => {
        const date = DateTime.fromISO(d.time);
        return date.toFormat("MM-dd_H");
      });
      detail_view_rect_list = [...new Set(detail_view_rect_list)];

      const calPercent = (date) => {
        return (DateTime.fromISO(date.time).toFormat("m") / 60).toFixed(2);
      };

      const shiftedRect = (scroll = false) => {
        const length = detail_view_rect_list.length;

        for (let i = 0; i < length; i++) {
          const id = detail_view_rect_list[i];
          const originalRect = document.getElementById(`rect-${id}`);
          let path;
          try {
            path = originalRect.nextElementSibling;
          } catch (e) {
            continue;
          }

          const clonedRect = originalRect.cloneNode(true);

          clonedRect.style.opacity = 1;
          clonedRect.removeAttribute("id");
          clonedRect.setAttribute("class", "clone");

          if (length === 1) {
            const left = calPercent(data[0]) * rect_size;

            const right = (1 - calPercent(data[data.length - 1])) * rect_size;

            clonedRect.x.baseVal.value += left;
            clonedRect.width.baseVal.value -= left + right;

            originalRect.parentNode.insertBefore(clonedRect, path);
          } else if (length === 2) {
            const left = calPercent(data[0]) * rect_size;
            if (i === 0) {
              clonedRect.x.baseVal.value += left;
              clonedRect.width.baseVal.value -= left;
            } else if (i === 1) {
              const right = calPercent(data[data.length - 1]) * rect_size;

              clonedRect.width.baseVal.value = right;
            }
            originalRect.parentNode.insertBefore(clonedRect, path);
          } else if (length > 2) {
            if (i === 0) {
              // Only process the first one
              const left = calPercent(data[0]) * rect_size;
              clonedRect.x.baseVal.value += left;
              clonedRect.width.baseVal.value -= left;
            } else if (i === length - 1) {
              // Only process the last one
              const right = (1 - calPercent(data[data.length - 1])) * rect_size;
              clonedRect.width.baseVal.value = right;
            }
            originalRect.parentNode.insertBefore(clonedRect, path);
          }

          if (i === length - 1 && scroll) {
            clonedRect.scrollIntoView({ behavior: "smooth", block: "center" });
          }
        }
      };

      shiftedRect();

      function handleClick() {
        d3.selectAll(`.day-view-rect`).attr("opacity", 0.2);
        d3.selectAll(`.clone`).remove();
        shiftedRect(true);
        // Select the parent node of the clicked rect
        const parent = d3.select(this.parentNode);

        // Select the sibling path of the clicked rect
        const siblingPath = parent.select("path:not(.domain)");

        // reset the highlighted path
        d3.selectAll("g.detail-view > path:not(.domain)").attr(
          "stroke",
          "#ff7f0e"
        );

        // Highlight the sibling path
        siblingPath.attr("stroke", "red");
      }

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

        g.append("rect")
          .attr("fill", getColorBand(__VM.colormap_picked, range - 1))
          .attr("opacity", 0.5)
          .attr("width", width)
          .attr("height", h)
          .attr("y", yy)
          .attr("range", range)
          .attr("cursor", "pointer")
          .on("click", handleClick);

        cumulativeHeight += h;
      }

      g.append("path")
        .datum(data)
        .attr("fill", "none")
        .attr("stroke", "#ff7f0e")
        .attr("stroke-width", 2.5)
        .attr(
          "d",
          d3
            .line()
            .x((d) => x(Number(DateTime.fromISO(d.time))))
            .y((d) => y(Number(d.reading)))
        );

      // highlight the first path
      // d3.select("g.detail-view > path:not(.domain)").attr("stroke", "red");
    },
    async loadData() {
      this.data_loaded = await d3.json(
        `../../dataset/${this.dataset_rendered}/treemap.json`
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
  <div>
    <svg ref="treemap" id="treemap"></svg>
    <div class="scrollable-div">
      <div ref="detail_view" class="grid grid-cols-[repeat(10,149px)]"></div>
    </div>
  </div>
</template>

<style scoped>
.scrollable-div {
  height: 400px;
  width: 1600px;
  overflow-y: scroll;
  position: fixed;
  margin-top: 10px;
}
</style>
