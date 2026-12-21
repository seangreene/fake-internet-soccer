import { renderSvelteComponent } from './utils/render.js';
import Fumbles from './components/Fumbles.svelte';

// Imported, not fetched: the data is built into this script, so the script's file name
// changes whenever the data does. (Fetched with new URL(..., import.meta.url), the JSON got
// a new name but the script kept its old one, and the deploy caches scripts for a year,
// so visitors kept loading old data.)
// { season, latest_gw, fumbles: [...] }
import data from '../_data/fumbles.json';

renderSvelteComponent(Fumbles, document.getElementById('scatter-plot'), {
  data: data.fumbles,
});
