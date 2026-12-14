<!--
  @component
  Generates an SVG y-axis along the left edge of the chart. If the y scale is a band scale, each tick sits in the middle of its band.
  (Svelte 3 / Layer Cake 8 version of the Layer Cake example.) Styles: styles/components/_axis.scss
 -->
<script>
  import { getContext } from 'svelte';

  const { width, yScale, xRange } = getContext('LayerCake');

  /** Show a horizontal mark at each tick */
  export let tickMarks = false;
  /** 'even' = label level with its tick, 'above' = label above it */
  export let labelPosition = 'even';
  /** With labelPosition 'even', lift the lowest label so it sits above the tick mark */
  export let snapBaselineLabel = false;
  /** Show gridlines extending into the chart area */
  export let gridlines = true;
  /** Length of the tick mark in pixels. Defaults to the widest label with 'above', otherwise 6 */
  export let tickMarkLength = undefined;
  /** Formats a tick value for display. Defaults to the scale's tickFormat for time scales, otherwise d => d.
   *  Return an array of strings for a multi-line label: one line each, centered on the tick. */
  export let format = undefined;
  /** A number (passed to d3's ticks()), an array of tick values, or a function that gets the default ticks and returns new ones */
  export let ticks = 4;
  /** The gap in pixels between the left edge of the chart area and the tick */
  export let tickGutter = 0;
  /** Horizontal offset of the label in pixels */
  export let dx = 0;
  /** Vertical offset of the label in pixels */
  export let dy = 0;
  /** Used to estimate the widest label; adjust for bigger fonts (or set tickMarkLength) */
  export let charPixelWidth = 7.25;
  /** Line spacing for multi-line labels, in em */
  export let lineHeight = 1.2;
  /** With labelPosition 'above' on a band scale: put the label above the band's top edge
   *  (e.g. above a bar) instead of above its middle */
  export let aboveBand = false;

  function calcStringLength(sum, val) {
    if (val === ',' || val === '.') return sum + charPixelWidth * 0.5;
    return sum + charPixelWidth;
  }

  $: isBandwidth = typeof $yScale.bandwidth === 'function';
  $: tickVals = Array.isArray(ticks)
    ? ticks
    : isBandwidth
      ? $yScale.domain()
      : typeof ticks === 'function'
        ? ticks($yScale.ticks())
        : $yScale.ticks(ticks);
  // A label as a list of lines (one line unless format returned an array). Each line is its
  // own <tspan> with its own x and dx, so the lines stay aligned (a dx on the <text> would
  // only shift the first line). The label's pixel nudge goes in the <text>'s y, not dy,
  // because the <tspan>s' dy would override it.
  $: linesOf = (tick) => [formatTick(tick)].flat();
  // Move the first line up so the block of lines is centered on the tick ('even'),
  // or ends just above it ('above')
  $: firstLineDy = (tick) =>
    (-(linesOf(tick).length - 1) * lineHeight) / (labelPosition === 'above' ? 1 : 2);
  $: isTime = $yScale.domain()[0] instanceof Date && typeof $yScale.tickFormat === 'function';
  $: formatTick = format ?? (isTime ? $yScale.tickFormat(typeof ticks === 'number' ? ticks : undefined) : (d) => d);
  $: widestTickLen = Math.max(
    10,
    Math.max(
      ...tickVals.flatMap((d) => linesOf(d).map((line) => line.toString().split('').reduce(calcStringLength, 0)))
    )
  );
  $: tickLen =
    tickMarks === true
      ? labelPosition === 'above'
        ? (tickMarkLength ?? widestTickLen)
        : (tickMarkLength ?? 6)
      : 0;
  // Labels start where the tick mark does. (With 'above' and no tick marks, tickLen is 0,
  // so the labels start at the chart's left edge.)
  $: x1 = -tickGutter - tickLen;
  $: halfBand = isBandwidth ? $yScale.bandwidth() / 2 : 0;
  $: maxTickValPx = Math.max(...tickVals.map($yScale));
</script>

<g class="axis y-axis">
  {#each tickVals as tick (tick)}
    {@const tickValPx = $yScale(tick)}
    <!-- Fall back to the left edge if the chart has no x dimension -->
    <g class="tick tick-{tick}" transform="translate({$xRange ? $xRange[0] : 0}, {tickValPx})">
      {#if gridlines === true}
        <line class="gridline" {x1} x2={$width} y1={halfBand} y2={halfBand} />
      {/if}
      {#if tickMarks === true}
        <line class="tick-mark" {x1} x2={x1 + tickLen} y1={halfBand} y2={halfBand} />
      {/if}
      <text
        x={x1}
        y={(aboveBand && labelPosition === 'above' ? 0 : halfBand) + dy + (labelPosition === 'above' || (snapBaselineLabel === true && tickValPx === maxTickValPx) ? -3 : 4)}
        text-anchor={labelPosition === 'above' ? 'start' : 'end'}
        >{#each linesOf(tick) as line, i}<tspan
            class="line-{i + 1}"
            x={x1}
            dx={dx + (labelPosition === 'even' ? -3 : 0)}
            dy="{i === 0 ? firstLineDy(tick) : lineHeight}em">{line}</tspan
          >{/each}</text
      >
    </g>
  {/each}
</g>
