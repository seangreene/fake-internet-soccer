<!--
  @component
  Points scored each gameweek by the top 10 bench-point scorers (bench_warmers.json's `scatter`):
  one dot per player per gameweek on that manager's roster, colored by roster status.
  Styles: styles/benchwarmers.scss
-->
<script>
  import { LayerCake, Svg, Html } from 'layercake';
  import { scaleBand, scaleSqrt } from 'd3-scale';
  import { rollup, sum } from 'd3-array';

  import ScatterSvg from './Scatter.svelte';
  import AxisX from './AxisX.svelte';
  import AxisY from './AxisY.svelte';
  import Legend from './Legend.svelte';
  import SizeLegend from './SizeLegend.svelte';
  import Tooltip from './Tooltip.svelte';
  import { statusColors } from '../utils/player_status.js';
  import { weekTicks } from '../utils/weeks.js';

  /** bench_warmers.json's `scatter` rows: { rank, player, team, pos, fantasy_team, gw, FPts, roster_status } */
  export let data;

  // 1. Clean up the rows. Layer Cake wants them flat: one row per dot (player + gameweek).
  //    No grouping needed: the y scale puts each player's dots on his own row.
  $: chartData = data.map((d) => ({
    rank: +d.rank,
    player: d.player,
    pos: d.pos,
    team: d.team,
    manager: d.fantasy_team,
    points: +d.FPts,
    gw: +d.gw,
    roster_status: d.roster_status, // for the dot colors
    pos_avg: +d.pos_avg, // that week's average for starters at his position

  }));

  // 2. Each player's total points while benched: Map { 1 => 155.5, ... }
  $: benchPoints = rollup(
    chartData.filter((d) => d.roster_status === 'Reserve'),
    (rows) => sum(rows, (d) => d.points),
    (d) => d.rank
  );

  // 3. Rank -> three-line label, for the y-axis:
  //    Map { 1 => ['NikkiPSG FC', 'Oliver McBurnie (F, HUL)', '101 total FPts on the bench'], ... }
  $: names = new Map(
    chartData.map((d) => [
      d.rank,
      [
        `${d.player} (${d.pos}, ${d.team}) · ${d.manager}`,
        `${(benchPoints.get(d.rank) ?? 0).toLocaleString('en-US', { maximumFractionDigits: 1 })} total FPts on the bench`,
      ],
    ])
  );
  // The ranks in order, 1-10: one band (row) each
  $: ranks = [...names.keys()].sort((a, b) => a - b);

  const xKey = 'gw';
  const yKey = 'rank';
  const rKey = 'points';

  const scalePadding = 10;

  // On narrow screens, put each label above its row of dots instead of beside it,
  // and shrink the dots so neighboring gameweeks don't overlap as much
  let width = 0;
  // (640px: below that, the 290px label column would leave the dots too little room)
  $: stackLabels = width > 0 && width < 640;
  $: rMax = stackLabels ? 8 : 12;

  // Circle size = fantasy points that week (square-root scale, so area tracks points).
  // Built here, not left to Layer Cake, so the size key uses the exact same scale.
  // clamp: negative weeks get the smallest size instead of a broken radius.
  $: maxPoints = Math.max(...chartData.map((d) => d.points));
  $: rDomain = [0, maxPoints];
  $: rRange = [1.5, rMax];
  $: radius = scaleSqrt().domain(rDomain).range(rRange).clamp(true);
  // Round sample values for the key, kept to ones the data actually reaches
  $: sizeKeyValues = [5, 15, 30].filter((v) => v <= maxPoints);

  // Rules and labels on every other gameweek, counted back from the latest (utils/weeks.js),
  // so the latest week is always labeled
  $: latestGw = Math.max(...chartData.map((d) => d.gw));
  $: weeks = weekTicks(latestGw);

  const fill = (d) => statusColors[d.roster_status] ?? '#ccc';

  // Legend: one item per roster status, in the same colors as the dots
  const legendItems = [
    { key: 'Reserve', label: 'Benched', color: statusColors.Reserve },
    { key: 'Active', label: 'Started', color: statusColors.Active },
    { key: 'Injured reserve', label: 'IR', color: statusColors['Injured reserve'] },
  ];

  // Tooltip: the dot being pointed at, tapped or focused, and where (from Scatter's on:hover)
  let tip = null;
  // 'Reserve' -> 'Benched' etc., the same words as the legend
  const statusLabels = Object.fromEntries(legendItems.map((it) => [it.key, it.label]));
  const fmtPoints = (n) => n.toLocaleString('en-US', { maximumFractionDigits: 1 });
  // Weeks he scored more than the average starter at his position. Those dots get a ring the
  // size of that average, so the colored band outside the ring is how much he beat it by.
  // Not on injured-reserve weeks.
  const beatAvg = (d) => d.roster_status !== 'Injured reserve' && d.points > d.pos_avg;
  // Same facts as the tooltip, for screen readers
  const dotLabel = (d) =>
    `${d.player}, gameweek ${d.gw}: ${statusLabels[d.roster_status] ?? d.roster_status}, ${fmtPoints(d.points)} FPts` +
    (beatAvg(d) ? `, beat the average starter at ${d.pos}` : '');



</script>

<!-- Outside .bench-chart, which has a fixed height for Layer Cake to fill -->
<div class="bench-legend dots">
  <Legend items={legendItems} label="Dot colors: roster status that week" />
  <SizeLegend
    values={sizeKeyValues}
    {radius}
    label="Points per week"
    note="Smallest dots = 0 or fewer points. Black circles indicate when a player scored more points than that week’s average starter for his position."
  />
</div>

<div class="bench-chart scatter" class:stack-labels={stackLabels} bind:clientWidth={width}>
  <LayerCake
    padding={{ top: stackLabels ? 70 : 30, right: 5, bottom: 10, left: stackLabels ? 0 : 300 }}
    x={xKey}
    y={yKey}
    r={rKey}
    rScale={scaleSqrt().clamp(true)}
    {rDomain}
    {rRange}
    xPadding={[scalePadding, scalePadding]}
    yScale={scaleBand().paddingInner(0.05)}
    yDomain={ranks}
    data={chartData}
  >
    <Svg>
      <!-- On top, like the own-goals chart, so the week numbers sit right above the first rows.
           On narrow screens they go higher (dy) to clear the first row's label, and the first and
           last are pinned to the edges (snapLabels) so the first isn't cut off. -->
      <AxisX
        position="top"
        ticks={weeks}
        dy={stackLabels ? -34 : -6}
        snapLabels={stackLabels && weeks[0] === 1}
      />
      <!-- stacked: labels sit above the dots, lifted clear of the biggest one plus a 6px gap -->
      <!-- gridlines: a rule along each row, through the middle of its dots.
           tickGutter: room between the labels and week 1's biggest dots (desktop) -->
      <AxisY
        format={(rank) => names.get(rank)}
        labelPosition={stackLabels ? 'above' : 'even'}
        tickGutter={stackLabels ? 0 : 12}
        dy={stackLabels ? -(rMax + 6) : 0}
      />
    </Svg>

    <Svg>
      <ScatterSvg {fill} ring={(d) => (beatAvg(d) ? d.pos_avg : null)} label={dotLabel} on:hover={(e) => (tip = e.detail)} />
    </Svg>

    <Html pointerEvents={false}>
      {#if tip}
        <Tooltip x={tip.x} y={tip.y} align={tip.align}>
          <strong>{tip.row.player}</strong> · GW {tip.row.gw}<br />
          {statusLabels[tip.row.roster_status] ?? tip.row.roster_status} · {fmtPoints(tip.row.points)} FPts<br />
          Avg. starting {tip.row.pos}: {fmtPoints(tip.row.pos_avg)} FPts
        </Tooltip>
      {/if}
    </Html>
  </LayerCake>
</div>
