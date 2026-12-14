import { json } from 'd3-fetch';
import { renderSvelteComponent } from './utils/render.js';
import RadialChart from './components/RadialCharts.svelte';

async function main() {
  // the first parameter should be the path to the file
  // the second parameter *must* be “import.meta.url”
  const url = new URL('../_data/points_by_position.json', import.meta.url);

  // Call it in
  const data = await json(url);

  const chartContainer = document.getElementById('radar-charts');

  // { latest_gw, points: [{ team, pos, points, avg_starters }, ...] }
  renderSvelteComponent(RadialChart, chartContainer, {
    data: data.points,
    latestGw: data.latest_gw, // for points per start in the tooltips
  });
}
main().catch(console.error);
