<!--
  @component
  Generates an SVG stacked bar chart. Each series takes its color from the `z` scale
  (Layer Cake 8 has no `c` scale). The data must be in D3 stack format, e.g. from Layer Cake's `stack()`.
  (Svelte 3 / Layer Cake 8 version of the Layer Cake example.)
 -->
<script>
  import { getContext } from 'svelte';

  const { data, xGet, yGet, yScale, zGet } = getContext('LayerCake');

  // A reactive `$:` function, not a plain `function`, so Svelte redraws the widths
  // when the scale changes (e.g. once the chart is measured after first load)
  $: barWidth = (d) => {
    const xVals = $xGet(d);
    return Math.max(0, xVals[1] - xVals[0]);
  };
</script>

<g class="bar-group">
  {#each $data as series}
    {#each series as d, i}
      <rect
        class="group-rect"
        data-id={i}
        x={$xGet(d)[0]}
        y={$yGet(d)}
        height={$yScale.bandwidth()}
        width={barWidth(d)}
        fill={$zGet ? $zGet(series) : '#ccc'}
      />
    {/each}
  {/each}
</g>
