<!--
  @component
  Generates an SVG x-axis along the bottom of the chart. If the x scale is a band scale, each tick sits in the middle of its band.
  (Svelte 3 / Layer Cake 8 version of the Layer Cake example.) Styles: styles/components/_axis.scss
 -->
<script>
  import { getContext } from 'svelte';

  const { width, height, xScale, yRange } = getContext('LayerCake');

  /** Show a vertical mark at each tick */
  export let tickMarks = false;
  /** Show gridlines extending into the chart area */
  export let gridlines = true;
  /** The length of the tick mark */
  export let tickMarkLength = 6;
  /** Show a solid line along the bottom of the chart */
  export let showBaseline = false;
  /** Align the first and last labels to the chart edges instead of centering them */
  export let snapLabels = false;
  /** Formats a tick value for display. Defaults to the scale's tickFormat for time scales, otherwise d => d */
  export let format = undefined;
  /** A number (passed to d3's ticks()), an array of tick values, or a function that gets the default ticks and returns new ones */
  export let ticks = undefined;
  /** The gap in pixels between the bottom of the chart area and the start of the tick */
  export let tickGutter = 0;
  /** Horizontal offset of the label in pixels */
  export let dx = 0;
  /** Vertical offset of the label in pixels. Defaults to 12 below the axis at the bottom, -6 above it at the top */
  export let dy = undefined;
  /** 'bottom' (default) or 'top': which edge of the chart the axis sits on. At the top, the labels
   *  go above the chart and the gridlines run down from it. */
  export let position = 'bottom';

  // reactive, so the anchors update when the ticks do
  $: textAnchor = (i) => {
    if (snapLabels === true) {
      if (i === 0) return 'start';
      if (i === tickVals.length - 1) return 'end';
    }
    return 'middle';
  };

  $: tickLen = tickMarks === true ? (tickMarkLength ?? 6) : 0;
  $: top = position === 'top';
  // the edge the axis sits on, and which way is "outward" (away from the chart) from it
  $: axisY = top ? ($yRange ? Math.min(...$yRange) : 0) : ($yRange ? Math.max(...$yRange) : $height);
  $: out = top ? -1 : 1;
  $: labelDy = dy ?? (top ? -6 : 12);
  $: isBandwidth = typeof $xScale.bandwidth === 'function';
  $: tickVals = Array.isArray(ticks)
    ? ticks
    : isBandwidth
      ? $xScale.domain()
      : typeof ticks === 'function'
        ? ticks($xScale.ticks())
        : $xScale.ticks(ticks);
  $: halfBand = isBandwidth ? $xScale.bandwidth() / 2 : 0;
  $: isTime = $xScale.domain()[0] instanceof Date && typeof $xScale.tickFormat === 'function';
  $: formatTick = format ?? (isTime ? $xScale.tickFormat(typeof ticks === 'number' ? ticks : undefined) : (d) => d);
</script>

<g class="axis x-axis" class:snapLabels>
  {#if showBaseline === true}
    <line class="baseline" y1={axisY} y2={axisY} x1="0" x2={$width} />
  {/if}

  {#each tickVals as tick, i (tick)}
    <!-- Without a y dimension, the axis falls back to the chart's top or bottom edge -->
    <g class="tick tick-{i}" transform="translate({$xScale(tick)},{axisY})">
      {#if gridlines === true}
        <!-- across the chart: up from the bottom axis, down from the top one -->
        <line class="gridline" x1={halfBand} x2={halfBand} y1={-out * $height} y2="0" />
      {/if}
      {#if tickMarks === true}
        <line class="tick-mark" x1={halfBand} x2={halfBand} y1={out * tickGutter} y2={out * (tickGutter + tickLen)} />
      {/if}
      <text x={halfBand} y={out * (tickGutter + tickLen)} {dx} dy={labelDy} text-anchor={textAnchor(i)}>{formatTick(tick)}</text>
    </g>
  {/each}
</g>
