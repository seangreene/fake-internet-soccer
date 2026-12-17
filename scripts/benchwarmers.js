import { renderSvelteComponent } from './utils/render.js';
import BenchwarmerScatter from './components/BenchwarmerScatter.svelte';
import BenchwarmerStackedBars from './components/BenchwarmerStackedBars.svelte';

// Imported, not fetched: the data is built into this script, so the script's file name
// changes whenever the data does. (Fetched with new URL(..., import.meta.url), the JSON got
// a new name but the script kept its old one, and the deploy caches scripts for a year,
// so visitors kept loading old data.)
// { season, latest_gw, scatter: [...], stacked: [...] }
import data from '../_data/bench_warmers.json';

renderSvelteComponent(BenchwarmerScatter, document.getElementById('scatter-plot'), {
  data: data.scatter,
});

renderSvelteComponent(BenchwarmerStackedBars, document.getElementById('stacked-bar-chart'), {
  data: data.stacked,
});
