<!--
  @component
  A text label above each dot, e.g. its value. Put it after the dots (Scatter) in the same
  <Svg>, so the labels draw on top. If the x or y scale is a band scale, each label sits over
  the middle of its band, like Scatter's dots.
  Styles: styles/components/_point-labels.scss
-->
<script>
  import { getContext } from 'svelte';

  const { data, xGet, yGet, xScale, yScale } = getContext('LayerCake');

  /** The text for each dot: (d) => string or number */
  export let text = (d) => d;
  /** The dots' radius in pixels (labels sit just above the top of the dot) */
  export let r = 7;
  /** Gap between the top of the dot and the bottom of the label, in pixels */
  export let gap = 4;

  $: cx = (d) => $xGet(d) + ($xScale.bandwidth ? $xScale.bandwidth() / 2 : 0);
  $: cy = (d) => $yGet(d) + ($yScale.bandwidth ? $yScale.bandwidth() / 2 : 0);
</script>

<g class="point-labels" aria-hidden="true">
  {#each $data as d}
    <text x={cx(d)} y={cy(d) - r - gap}>{text(d)}</text>
  {/each}
</g>
