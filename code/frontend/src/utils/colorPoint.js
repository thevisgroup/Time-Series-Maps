import * as d3 from "d3";

export function getColorPoint(reading) {
  if (reading >= 400 || reading < 50) return 4;
  if (reading >= 250 || reading < 60) return 2;
  if (reading >= 180 || reading < 70) return 1;
  return 0;
}

export function getColorBand(colormap, max, min) {
  switch (colormap) {
    case "IDC":
      colormap = colormapIDC;
      break;
    case "Rainbow":
      colormap = colormapRainbow;
      break;
  }

  if (!min) {
    if (max < 50) return colormap[0];
    if (max < 60) return colormap[1];
    if (max < 70) return colormap[2];
    if (max >= 400) return colormap[6];
    if (max >= 250) return colormap[5];
    if (max >= 180) return colormap[4];
    return colormap[3];
  }

  if (max >= 400 || max < 50 || min >= 400 || min < 50) return colormap[0];
  if (max >= 250 || max < 60 || min >= 250 || min < 60) return colormap[1];
  if (max >= 180 || max < 70 || min >= 180 || min < 70) return colormap[2];
  return colormap[3];
}

export const colormapIDC = [
  "#e13800",
  "#ff7f00",
  "#ffff33",
  "#4daf4a",
  "#ffff33",
  "#ff7f00",
  "#e13800",
];

// https://d3js.org/d3-scale-chromatic/diverging#interpolateSpectral
// “Spectral” diverging color scheme represented as an RGB string.
export const colormapRainbow = [
  "#3288bd",
  "#99d594",
  "#e6f598",
  "#ffffbf",
  "#fee08b",
  "#fc8d59",
  "#d53e4f",
];

export const colormapBlueHue = d3.schemePuBu[7];
