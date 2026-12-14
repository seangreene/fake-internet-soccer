<!--
  @component
  Weeks on the bench for the top 10 (bench_warmers.json's `stacked`): one bar per player,
  stacked by weeks benched / started / on injured reserve with that manager.
  Styles: styles/benchwarmers.scss
-->
<script>
  import { LayerCake, Svg, flatten, stack } from 'layercake';

  import { scaleBand, scaleOrdinal } from 'd3-scale';
  import { pluralize } from 'journalize';
  import { range } from 'd3-array';

  import BarStacked from './BarStacked.svelte';
  import AxisX from './AxisX.svelte';
  import AxisY from './AxisY.svelte';
  import Legend from './Legend.svelte';
  import { statusColors } from '../utils/player_status.js';

  /** bench_warmers.json's `stacked` rows: { player, team, pos, fantasy_team, benched, started, injured_reserve, bench_pts } */
  export let data;

  // Each stacked point is a [start, end] pair, so the x accessor is those two indexes
  const xKey = [0, 1];
  const yKey = 'player';
  // Layer Cake 8 has no `c` scale; the series color goes through `z` instead
  const zKey = 'key';

  // The stacked segments. Listed explicitly: the rows also have team, pos, bench_pts...,
  // which aren't weeks and mustn't be stacked.
  const seriesNames = ['benched', 'started', 'injured_reserve'];
  // const seriesColors = ['#00bbff', '#8bcef6', '#c4e2ed'];

  const seriesLabels = ['Benched', 'Started', 'IR'];

  const seriesColors = Object.values(statusColors);

  // Legend: one item per stacked segment, in the same order and colors as the bars
  const legendItems = seriesNames.map((key, i) => ({ key, label: seriesLabels[i], color: seriesColors[i] }));

  // Player -> three-line label for the y-axis, like the scatter's:
  // ['Jack Grealish (M, EVE)', 'Manager FC', '10 weeks on the bench']
  const labels = new Map(
    data.map((d) => [
      d[yKey],
      [`${d.player} (${d.pos}, ${d.team})`, d.fantasy_team],
    ])
  );

  const stackedData = stack(data, seriesNames);

  // On narrow screens, put each label above its bar instead of beside it (same 640px
  // cutoff as the scatter). The bars get thinner to leave room for the labels between them.
  let width = 0;
  $: stackLabels = width > 0 && width < 640;

  // Rules and labels on the odd weeks (1, 3, 5...), like the scatter.
  // The longest bar is every week of the season so far.
  const mostWeeks = Math.max(...data.map((d) => seriesNames.reduce((total, key) => total + d[key], 0)));
  const oddWeeks = range(1, mostWeeks + 1, 2);
  // yDomain (below) keeps the bars in the data's order, most weeks benched first,
  // instead of a band scale's default alphabetical order
</script>

<!-- Outside .bench-chart, which has a fixed height for Layer Cake to fill -->
<div class="bench-legend">
  <Legend items={legendItems} label="Bar colors: weeks benched, started and on injured reserve" />
</div>

<div class="bench-chart stacked" class:stack-labels={stackLabels} bind:clientWidth={width}>
  <LayerCake
    padding={{ top: stackLabels ? 34 : 0, bottom: 20, left: stackLabels ? 0 : 175 }}
    x={xKey}
    y={(d) => d.data[yKey]}
    z={zKey}
    yScale={scaleBand().paddingInner(stackLabels ? 0.65 : 0.05)}
    yDomain={data.map((d) => d[yKey])}
    zScale={scaleOrdinal()}
    zDomain={seriesNames}
    zRange={seriesColors}
    flatData={flatten(stackedData)}
    data={stackedData}
  >
    <Svg>
      <!-- No snapLabels: it pins the first and last labels to the chart's edges, but 1 and 13 aren't at the edges -->
      <AxisX showBaseline ticks={oddWeeks} />
      <!-- stacked: labels sit just above each bar -->
      <AxisY
        gridlines={false}
        format={(player) => labels.get(player)}
        labelPosition={stackLabels ? 'above' : 'even'}
        aboveBand
        dy={stackLabels ? -2 : 0}
      />
      <BarStacked />
    </Svg>
  </LayerCake>
</div>
