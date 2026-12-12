<!--
  @component
  Generates an SVG bar chart. The y scale must be a band scale.
  (Svelte 3 / Layer Cake 8 version of the Layer Cake example.)
 -->
<script>
  import { getContext } from 'svelte';

  // Layer Cake 8 shares its values as Svelte stores; read them with $ in the markup
  const { data, xGet, yGet, xScale, yScale, x, zGet } = getContext('LayerCake');

  /** @type {string} [fill] - Used for every bar. Leave it out and set a `z` scale (e.g. zScale={scaleOrdinal()} with zRange of colors) on <LayerCake> to color each bar from its data. */
  export let fill = undefined;
  /** @type {string} [stroke='#000'] */
  export let stroke = '#000';
  /** @type {number} [strokeWidth=0] */
  export let strokeWidth = 0;
  /** @type {boolean} [showLabels=false] - Show the numbers for each bar. */
  export let showLabels = false;

  // Use the `fill` prop if there is one, then the `z` scale's color, then the default
  function getFill(d) {
    return fill ?? ($zGet ? $zGet(d) : null) ?? '#00bbff';
  }

  // Each bar starts at zero and runs out to its value, so a negative value
  // runs the other way. Keep zero inside your xDomain.
  $: zeroX = $xScale(0);
</script>

<g class="bar-group">
  {#each $data as d, i}
    {@const valueX = $xGet(d)}
    {@const yPos = $yGet(d)}
    {@const barHeight = $yScale.bandwidth()}
    {@const xValue = $x(d)}
    <rect
      class="group-rect"
      data-id={i}
      x={Math.min(zeroX, valueX)}
      y={yPos}
      height={barHeight}
      width={Math.abs(valueX - zeroX)}
      fill={getFill(d)}
      {stroke}
      stroke-width={strokeWidth}
    />
    {#if showLabels && xValue != null}
      <text
        x={valueX < zeroX ? valueX - 4 : valueX + 4}
        y={yPos + barHeight / 2}
        dominant-baseline="middle"
        text-anchor={valueX < zeroX ? 'end' : 'start'}>{xValue}</text
      >
    {/if}
  {/each}
</g>

<style>
  text {
    font-size: 12px;
  }
</style>
