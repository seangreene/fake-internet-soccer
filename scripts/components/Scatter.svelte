<!--
  @component
  Generates an SVG scatter plot. If the x or y scale is a band scale, each circle sits in the middle of its band.
  (Svelte 3 / Layer Cake 8 version of the Layer Cake example.)

  on:hover fires with { row, x, y, align } when a dot is pointed at, tapped or focused with the
  keyboard, and with null when it's left. x/y is the top of the dot, in chart pixels, ready for
  <Tooltip>; align keeps a tooltip near the chart's left or right edge inside the chart.
  Styles: styles/components/_scatter.scss
 -->
<script>
  import { createEventDispatcher, getContext } from 'svelte';

  // Layer Cake 8 shares its values as Svelte stores; read them with $
  const { data, xGet, yGet, rGet, rScale, xScale, yScale, width } = getContext('LayerCake');

  /** A fixed radius in pixels. Leave it out to size the circles with Layer Cake's r scale. */
  export let r = undefined;
  /** The circle's fill color, or a function of the row: (d) => color */
  export let fill = '#0cf';
  /** The circle's stroke color */
  export let stroke = '#000';
  /** The circle's stroke width in pixels */
  export let strokeWidth = 0;
  /** Optional: (d) => a value to draw as an outline ring centered on the dot, sized with the
   *  same r scale as the dots; return null for no ring */
  export let ring = null;
  /** false: plain dots, with no hover, tap or keyboard focus (for a chart with no tooltip) */
  export let interactive = true;
  /** Accessible name for each dot, as a function of the row */
  export let label = () => '';

  const dispatch = createEventDispatcher();

  $: fillOf = (d) => (typeof fill === 'function' ? fill(d) : fill);
  $: cx = (d) => $xGet(d) + ($xScale.bandwidth ? $xScale.bandwidth() / 2 : 0);
  $: cy = (d) => $yGet(d) + ($yScale.bandwidth ? $yScale.bandwidth() / 2 : 0);
  $: radius = (d) => r ?? $rGet(d);

  // Within this many pixels of an edge, the tooltip lines up with that edge instead of centering
  const edge = 80;

  let active = null;
  function show(d) {
    active = d;
    const x = cx(d);
    const align = x < edge ? 'left' : x > $width - edge ? 'right' : 'center';
    dispatch('hover', { row: d, x, y: cy(d) - radius(d), align });
  }
  // Hover in/out only counts for a mouse. A tap on a phone also fires a "leave" right away,
  // which would close the tooltip as soon as it opened; there, tapping elsewhere closes it (blur).
  function hide() {
    active = null;
    dispatch('hover', null);
  }
</script>

<g class="scatter-group">
  {#each $data as d}
    {#if interactive}
      <circle
        class="dot interactive"
        class:active={d === active}
        cx={cx(d)}
        cy={cy(d)}
        r={radius(d)}
        fill={fillOf(d)}
        {stroke}
        stroke-width={strokeWidth}
        tabindex="0"
        role="button"
        aria-label={label(d)}
        on:pointerenter={(e) => e.pointerType === 'mouse' && show(d)}
        on:pointerleave={(e) => e.pointerType === 'mouse' && hide()}
        on:click={() => show(d)}
        on:focus={() => show(d)}
        on:blur={hide}
        on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && show(d)}
      />
    {:else}
      <circle
        class="dot"
        cx={cx(d)}
        cy={cy(d)}
        r={radius(d)}
        fill={fillOf(d)}
        {stroke}
        stroke-width={strokeWidth}
      />
    {/if}
  {/each}
  <!-- Rings go on top of every dot so a neighbor never covers one. They ignore the pointer,
       so hovering still hits the dot underneath. -->
  {#if ring}
    {#each $data.filter((d) => ring(d) != null) as d}
      <circle class="dot-ring" cx={cx(d)} cy={cy(d)} r={$rScale(ring(d))} />
    {/each}
  {/if}
</g>
