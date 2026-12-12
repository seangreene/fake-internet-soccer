<!--
  @component
  A small tooltip box, positioned at x/y inside the chart (pixels from its top-left).
  Put it in a LayerCake <Html> layer; whatever goes inside becomes the tooltip body.
  Styles: styles/components/_tooltip.scss

  <Tooltip x={100} y={80}>Some text</Tooltip>
-->
<script>
  /** Horizontal position, in pixels from the chart's left edge */
  export let x;
  /** Vertical position, in pixels from the chart's top edge */
  export let y;
  /** Gap between the point and the bottom of the tooltip, in pixels */
  export let offset = 12;
</script>

<div class="tooltip" role="tooltip" style="left: {x}px; top: {y - offset}px;">
  <slot />
</div>
