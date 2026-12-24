import { renderSvelteComponent } from './utils/render.js';
import OwnGoals from './components/OwnGoals.svelte';

// Imported, not fetched: the data is built into this script, so the script's file name
// changes whenever the data does. (Fetched with new URL(..., import.meta.url), the JSON got
// a new name but the script kept its old one, and the deploy caches scripts for a year,
// so visitors kept loading old data.)
// { season, latest_gw, owngoals: [...] }
import data from '../_data/owngoals.json';

renderSvelteComponent(OwnGoals, document.getElementById('scatter-plot'), {
  data: data.owngoals.slice(0, 15),
  latestGw: data.latest_gw, // the axis runs to the season's latest gameweek
});