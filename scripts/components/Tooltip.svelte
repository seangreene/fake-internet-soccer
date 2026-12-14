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
  /** 'center' (default) centers the box on x; 'left' / 'right' put its left / right edge at x,
   *  for points near the chart's edges, so the box doesn't hang off the side */
  export let align = 'center';
</script>

<div
  class="tooltip"
  class:align-left={align === 'left'}
  class:align-right={align === 'right'}
  role="tooltip"
  style="left: {x}px; top: {y - offset}px;"
>
  <slot />
</div>
