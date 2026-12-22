<!--
  @component
  Points scored each gameweek by the top 10 bench-point scorers (bench_warmers.json's `scatter`):
  one dot per player per gameweek on that manager's roster, colored by roster status.
  Styles: styles/benchwarmers.scss
-->
<script>
  import { LayerCake, Svg, Html } from 'layercake';
  import { scaleBand, scaleSqrt, scaleLinear } from 'd3-scale';
  import { range, extent } from 'd3-array';

  import ScatterSvg from './Scatter.svelte';
  import RangeLines from './RangeLines.svelte';
  import PointLabels from './PointLabels.svelte';
  import AxisX from './AxisX.svelte';
  import AxisY from './AxisY.svelte';

  import SizeLegend from './SizeLegend.svelte';
  import Tooltip from './Tooltip.svelte';
  import { statusColors } from '../utils/player_status.js';

  /** bench_warmers.json's `scatter` rows: { rank, player, team, pos, fantasy_team, gw, FPts, roster_status } */
  export let data;

  $: console.log(data)

  // 1. Clean up the rows. Layer Cake wants them flat: one row per dot (player + gameweek).
  //    No grouping needed: the y scale puts each player's dots on his own row.
  $: chartData = data.map((d, i) => ({
    row: i + 1,
    rank: +d.rank,
    player: d.player,
    pos: d.pos,
    team: d.team,
    manager: d.dropped_by,
    new_team: d.new_team,
    points: +d.FPts,
    gw: +d.gw,
    week_picked: +d.week_picked, 

  }));

  // 3. Rank -> three-line label, for the y-axis:
  //    Map { 1 => ['NikkiPSG FC', 'Oliver McBurnie (F, HUL)', '101 total FPts on the bench'], ... }
  $: names = new Map(
    chartData.map((d) => [
      d.row,
      [
        `${d.player} (${d.pos}, ${d.team})`, // like the bench page: "Player (pos, PL club)"
        `${d.manager} → ${d.new_team}`,
      ],
    ])
  );
  // The ranks in order, 1-10: one band (row) each
  $: rows = chartData.map((d) => d.row);

  const xKey = 'gw';
  const yKey = 'row';
  const rKey = 'points';

  const scalePadding = 10;

  // On narrow screens, put each label above its row of dots instead of beside it,
  // and shrink the dots so neighboring gameweeks don't overlap as much
  let width = 0;
  // (640px: below that, the 290px label column would leave the dots too little room)
  $: stackLabels = width > 0 && width < 640;
  $: rMax = stackLabels ? 8 : 12;

  // Dots are one size; their points are written above them (PointLabels)
  const dotR = 7;
  // How far a narrow screen's row label sits above its dot: dot + points label + gap
  const pointLabelHeight = 14;

  // Circle size = fantasy points that week (square-root scale, so area tracks points).
  // Built here, not left to Layer Cake, so the size key uses the exact same scale.
  // clamp: negative weeks get the smallest size instead of a broken radius.
  $: maxPoints = Math.max(...chartData.map((d) => d.points));
  $: rDomain = [0, maxPoints];
  $: rRange = [0, rMax];
  $: radius = scaleSqrt().domain(rDomain).range(rRange).clamp(true);
  // Round sample values for the key, kept to ones the data actually reaches
  $: sizeKeyValues = [5, 15, 25].filter((v) => v <= maxPoints);

  // Rules and labels on the odd gameweeks (1, 3, 5...), like the bar chart
  $: latestGw = Math.max(...chartData.map((d) => d.gw));
  $: oddWeeks = range(1, latestGw + 1, 2);

  const fmtPoints = (n) => n.toLocaleString('en-US', { maximumFractionDigits: 1 });

  $: pointsColor = scaleLinear()
    .domain(extent(chartData, (d) => d.points))
    .range(['#f4c7a1', '#b2182b']);

  const fill = (d) => pointsColor(d.points);

</script>

<div class="owngoals-chart scatter" class:stack-labels={stackLabels} bind:clientWidth={width}>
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
    xDomain={[1, latestGw]}
    yDomain={rows}
    data={chartData}
  >
    <Svg>
      <!-- On top, so the week numbers sit right above the first rows instead of below all 15.
           "GW" on the first label says what the numbers are. -->
      <!-- On narrow screens the first row's label reaches above the chart, so the week
           numbers go higher (dy) to clear it, and the first and last labels are pinned to the
           edges (snapLabels) so "GW 1" isn't cut off -->
      <AxisX
        position="top"
        ticks={oddWeeks}
        format={(gw) => (gw === 1 ? `${gw}` : gw)}
        dy={stackLabels ? -34 : -6}
        snapLabels={stackLabels}
      />
      <!-- stacked: labels sit above the dots, lifted clear of the biggest one plus a 6px gap -->
      <!-- gridlines: a rule along each row, through the middle of its dots.
           tickGutter: room between the labels and week 1's biggest dots (desktop) -->
      <AxisY
        format={(rank) => names.get(rank)}
        labelPosition={stackLabels ? 'above' : 'even'}
        tickGutter={stackLabels ? 0 : 12}
        dy={stackLabels ? -(dotR + pointLabelHeight + 6) : 0}
      />
      <RangeLines />
      <!-- No tooltip on this chart, so the dots aren't clickable -->
      <ScatterSvg r={dotR} {fill} interactive={false} />
      <PointLabels r={dotR} text={(d) => fmtPoints(d.points)} />
    </Svg>

  </LayerCake>
</div>