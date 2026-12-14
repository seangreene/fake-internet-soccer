<!--
  @component
  Key for circle sizes: a few sample values, each drawn as a circle at the size the chart uses.

  values: the sample values, e.g. [5, 15, 30]
  radius: the chart's own radius scale (value => radius in pixels), so the key matches the dots
  label:  what size measures, e.g. "Fantasy points that week"
  note:   optional extra line, e.g. what the smallest dots mean

  Styles: styles/components/_size-legend.scss
-->
<script>
  export let values = [];
  export let radius;
  export let label = '';
  export let note = '';

  // Every circle gets the same-size box (the biggest circle's), so they line up on one center line.
  // pad: room around the biggest circle for a stroke, which is drawn half outside the circle's edge
  // and would otherwise be clipped by the box. 2px covers strokes up to 4px wide.
  const pad = 2;
  $: box = 2 * Math.max(...values.map(radius)) + 2 * pad;
</script>

<div class="size-legend" role="img" aria-label="{label}: circles sized for {values.join(', ')}">
  {#if label}<span class="size-legend-label">{label}</span>{/if}
  {#each values as value}
    <span class="size-legend-item">
      <svg width={box} height={box} aria-hidden="true">
        <circle cx={box / 2} cy={box / 2} r={radius(value)} />
      </svg>
      {value}
    </span>
  {/each}
  {#if note}<span class="size-legend-note">{note}</span>{/if}
</div>
