import { json } from 'd3-fetch';
import { renderSvelteComponent } from './utils/render.js';
import BenchwarmerScatter from './components/BenchwarmerScatter.svelte';
import BenchwarmerStackedBars from './components/BenchwarmerStackedBars.svelte';

async function main() {
  // the first parameter should be the path to the file
  // the second parameter *must* be “import.meta.url”
  const url = new URL('../_data/bench_warmers.json', import.meta.url);
  const { scatter, stacked, latest_gw } = await json(url);

  const scatterContainer = document.getElementById('scatter-plot');

  // { latest_gw, points: [{ team, pos, points, avg_starters }, ...] }
  renderSvelteComponent(BenchwarmerScatter, scatterContainer, {
    data: scatter
  });

  const stackedBarContainer = document.getElementById('stacked-bar-chart');

  // { latest_gw, points: [{ team, pos, points, avg_starters }, ...] }
  renderSvelteComponent(BenchwarmerStackedBars, stackedBarContainer, {
    data: stacked
  });  
}
main().catch(console.error);