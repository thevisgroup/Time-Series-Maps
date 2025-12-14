export function createGradient(select) {
  const gradient = select
    .select("defs")
    .append("linearGradient")
    .attr("id", "gradient")
    .attr("x1", "0%")
    .attr("y1", "100%")
    .attr("x2", "0%")
    .attr("y2", "0%");

  gradient
    .append("stop")
    .attr("offset", "0%")
    .attr("style", "stop-color:#CCC;stop-opacity:0.05");

  gradient
    .append("stop")
    .attr("offset", "100%")
    .attr("style", "stop-color:#CCC;stop-opacity:.5");
}
