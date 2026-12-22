<script>
  import { getContext } from 'svelte';
  const { data, xScale, yGet, yScale } = getContext('LayerCake');
  export let x0 = (d) => d.week_picked;
  export let x1 = (d) => d.gw;
  $: half = $yScale.bandwidth ? $yScale.bandwidth() / 2 : 0;
</script>

<g class="range-lines">
  {#each $data as d}
    <line x1={$xScale(x0(d))} x2={$xScale(x1(d))} y1={$yGet(d) + half} y2={$yGet(d) + half} />
  {/each}
</g>