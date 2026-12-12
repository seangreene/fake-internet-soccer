import { renderDatawrapper } from './components/datawrapper';

async function main() {
  const chartsMetadata = document.getElementById('chartsMetadata');
  const chartsMetadataParsed = JSON.parse(chartsMetadata.textContent);

  // latest published versions looked up at build time by
  // _workspace/datawrapper-versions.mjs; these win over charts.json
  const versionsEl = document.getElementById('datawrapperVersions');
  const latestVersions = versionsEl ? JSON.parse(versionsEl.textContent) : {};

  const latestSeason = Math.max(...Object.keys(chartsMetadataParsed).map(Number));

  // [chartId, version] for one of a season's charts, or null if that season doesn't have it
  function getChartInfo(season, type) {
    const chart = chartsMetadataParsed[season]?.[type];
    if (!chart) return null;
    return [chart.chart_id, latestVersions[chart.chart_id] || chart.version];
  }

  // Show or hide a chart's whole section: its .chart wrapper and the spacer above it
  function setSectionVisible(container, visible) {
    const section = container.closest('.chart');
    section.hidden = !visible;
    if (section.previousElementSibling?.classList.contains('spacer')) {
      section.previousElementSibling.hidden = !visible;
    }
  }

  // Charts that switch with the season dropdown (keys in _data/charts.json)
  const seasonCharts = {
    standings: document.getElementById('bump-chart'), // "Race to the bottom"
    h2h: document.getElementById('h2h-chart'),
    thumpings: document.getElementById('thumpings-chart'),
  };

  function renderSeason(season) {
    for (const [type, container] of Object.entries(seasonCharts)) {
      const info = getChartInfo(season, type);
      // e.g. a past season whose thumpings haven't been backfilled yet
      setSectionVisible(container, !!info);
      if (info) renderDatawrapper(container, ...info);
    }
    // the form table is only for the current season
    setSectionVisible(formChartContainer, !!formChart && Number(season) === latestSeason);
  }

  // Form table: one Datawrapper chart the scores notebook overwrites every run (_data/form.json)
  const formChartContainer = document.getElementById('form-chart');
  const formEl = document.getElementById('formMetadata');
  const formMeta = formEl ? JSON.parse(formEl.textContent) : null;
  const formVersion = formMeta && (latestVersions[formMeta.chart_id] || formMeta.version);
  const formChart = formVersion ? [formMeta.chart_id, formVersion] : null;
  if (formChart) renderDatawrapper(formChartContainer, ...formChart);

  // first load: the newest season
  renderSeason(latestSeason);

  // season selector dropdown
  const select = document.getElementById('season-select');
  select.addEventListener('change', () => renderSeason(select.value));
}
main().catch(console.error);
