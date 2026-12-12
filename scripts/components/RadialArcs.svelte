<!--
  @component
  Radial (polar area) diagram, like the Altair sketch: each row is a wedge.
  A wedge's angle is its share of the total, and its length (radius) grows with
  its value on a square-root scale, so area tracks points.
  Use inside <LayerCake data={rows}> with <Svg>.
 -->
<script>
  import { getContext, createEventDispatcher } from 'svelte';
  import { pie, arc } from 'd3-shape';
  import { scaleSqrt } from 'd3-scale';

  const { data, width, height } = getContext('LayerCake');

  /** Field with the value for each wedge */
  export let value = 'points';
  /** Field with each wedge's category, used for color and the label */
  export let category = 'pos';
  /** Largest value across ALL charts, so wedges are comparable between charts */
  export let maxValue;
  /** Category -> color */
  export let colors = {};
  /** Hole in the middle, in pixels (Altair: innerRadius=20) */
  export let innerRadius = 20;
  /** Room left around the outside for labels, in pixels */
  export let labelPad = 16;
  /** Category to emphasize (e.g. 'D'); the other wedges fade. null = no fading */
  export let highlight = null;
  /** Opacity of the faded wedges */
  export let fadedOpacity = 0.4;

  // on:hover fires with { row, x, y } (x/y in chart pixels) when a wedge is pointed
  // at, tapped or focused with the keyboard; on:hover with null when it's left.
  const dispatch = createEventDispatcher();

  $: opacityOf = (cat) => (highlight && cat !== highlight ? fadedOpacity : 1);

  $: outerMax = Math.max(innerRadius + 1, Math.min($width, $height) / 2 - labelPad);

  // Altair: Radius("FPts").scale(type="sqrt", zero=True, rangeMin=20)
  $: rScale = scaleSqrt().domain([0, maxValue]).range([innerRadius, outerMax]);

  // Altair: Theta("FPts").stack(True). sort(null) keeps the data's order (G, D, M, F)
  $: slices = pie().value((d) => d[value]).sort(null)($data);

  $: wedge = arc()
    .innerRadius(innerRadius)
    .outerRadius((s) => rScale(s.data[value]));

  // Point just past the end of a wedge, along its middle (Altair: radiusOffset=10).
  // Written as a reactive `$:` function, not a plain `function`, so Svelte redraws the
  // labels whenever rScale changes (e.g. when the chart is measured after first load).
  $: labelPos = (s) => {
    const mid = (s.startAngle + s.endAngle) / 2 - Math.PI / 2;
    const r = rScale(s.data[value]) + 10;
    return [r * Math.cos(mid), r * Math.sin(mid)];
  };

  // pointer position inside the chart, from a mouse or touch event on a wedge
  function pointerPos(e) {
    const box = e.currentTarget.ownerSVGElement.getBoundingClientRect();
    return { x: e.clientX - box.left, y: e.clientY - box.top };
  }

  // the middle of a wedge, in chart pixels (for keyboard focus, which has no pointer)
  function wedgeCenter(s) {
    const [cx, cy] = wedge.centroid(s);
    return { x: $width / 2 + cx, y: $height / 2 + cy };
  }

  // the wedge being pointed at or focused; outlined on top of the others
  let active = null;

  function show(s, pos) {
    active = s;
    dispatch('hover', { row: s.data, ...pos });
  }
  function hide() {
    active = null;
    dispatch('hover', null);
  }
</script>

<g class="radial-arcs" transform="translate({$width / 2}, {$height / 2})">
  {#each slices as s}
    <path
      class="wedge"
      d={wedge(s)}
      fill={colors[s.data[category]] || '#ccc'}
      fill-opacity={opacityOf(s.data[category])}
      stroke="#fff"
      stroke-width="1"
      tabindex="0"
      role="button"
      aria-label="{s.data[category]}: {Math.round(s.data[value])} points"
      on:mousemove={(e) => show(s, pointerPos(e))}
      on:click={(e) => show(s, pointerPos(e))}
      on:mouseleave={hide}
      on:focus={() => show(s, wedgeCenter(s))}
      on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && show(s, wedgeCenter(s))}
      on:blur={hide}
    />
  {/each}
  <!-- SVG draws in document order, so the outline comes after every wedge to sit on top -->
  {#if active}
    <path class="wedge-outline" d={wedge(active)} />
  {/if}
  {#each slices as s}
    {@const [lx, ly] = labelPos(s)}
    {#if s.data[value] > 0}
      <text x={lx} y={ly} text-anchor="middle" dominant-baseline="middle" opacity={opacityOf(s.data[category])}>
        {Math.round(s.data[value]).toLocaleString()}
      </text>
    {/if}
  {/each}
</g>
