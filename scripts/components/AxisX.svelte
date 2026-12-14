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
  /** Vertical offset of the label in pixels */
  export let dy = 12;

  // reactive, so the anchors update when the ticks do
  $: textAnchor = (i) => {
    if (snapLabels === true) {
      if (i === 0) return 'start';
      if (i === tickVals.length - 1) return 'end';
    }
    return 'middle';
  };

  $: tickLen = tickMarks === true ? (tickMarkLength ?? 6) : 0;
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
    <line class="baseline" y1={$height} y2={$height} x1="0" x2={$width} />
  {/if}

  {#each tickVals as tick, i (tick)}
    <!-- Fall back to the chart height if the chart has no y dimension -->
    <g class="tick tick-{i}" transform="translate({$xScale(tick)},{$yRange ? Math.max(...$yRange) : $height})">
      {#if gridlines === true}
        <line class="gridline" x1={halfBand} x2={halfBand} y1={-$height} y2="0" />
      {/if}
      {#if tickMarks === true}
        <line class="tick-mark" x1={halfBand} x2={halfBand} y1={tickGutter} y2={tickGutter + tickLen} />
      {/if}
      <text x={halfBand} y={tickGutter + tickLen} {dx} {dy} text-anchor={textAnchor(i)}>{formatTick(tick)}</text>
    </g>
  {/each}
</g>
