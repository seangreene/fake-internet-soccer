import { renderSvelteComponent } from './utils/render.js';
import RadialChart from './components/RadialCharts.svelte';

// Imported, not fetched: the data is built into this script, so the script's file name
// changes whenever the data does. (Fetched with new URL(..., import.meta.url), the JSON got
// a new name but the script kept its old one, and the deploy caches scripts for a year,
// so visitors kept loading old data.)
// { latest_gw, points: [{ team, pos, points, avg_starters }, ...] }
import data from '../_data/points_by_position.json';

renderSvelteComponent(RadialChart, document.getElementById('radar-charts'), {
  data: data.points,
  latestGw: data.latest_gw, // for points per start in the tooltips
});
