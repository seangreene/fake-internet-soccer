<!--
	@component
	Generates SVG axis lines and labels around a circle, for radar charts. The keys of the x accessor become the labels.
	(Svelte 3 / Layer Cake 8 version of the Layer Cake example.)
 -->
<script>
	import { getContext } from 'svelte';

	// Layer Cake 8 shares its values as Svelte stores; read them with $
	const { width, height, xScale, extents, config } = getContext('LayerCake');

	/** @type {number} [lineLengthFactor=1.1] - How far to extend the lines from the center. `1` = the circle's edge. */
	export let lineLengthFactor = 1.1;
	/** @type {number} [labelPlacementFactor=1.25] - How far to place the labels from the center. `1` = the circle's edge. */
	export let labelPlacementFactor = 1.25;

	// The largest x value, scaled, is the outer circle's radius
	$: outerRadius = $xScale(Math.max(...$extents.x));
	$: lineLength = outerRadius * lineLengthFactor;
	$: labelPlacement = outerRadius * labelPlacementFactor;
	$: angleSlice = (Math.PI * 2) / $config.x.length;

	function anchor(total, i) {
		if (i === 0 || i === total / 2) {
			return 'middle';
		} else if (i < total / 2) {
			return 'start';
		}
		return 'end';
	}
</script>

<g transform="translate({$width / 2}, {$height / 2})">
	<circle cx="0" cy="0" r={outerRadius} stroke="#ccc" stroke-width="1" fill="#CDCDCD" fill-opacity="0.1" />
	<circle cx="0" cy="0" r={outerRadius / 2} stroke="#ccc" stroke-width="1" fill="none" />

	{#each $config.x as label, i}
		{@const thisAngleSlice = angleSlice * i - Math.PI / 2}
		<line
			x1="0"
			y1="0"
			x2={lineLength * Math.cos(thisAngleSlice)}
			y2={lineLength * Math.sin(thisAngleSlice)}
			stroke="#ccc"
			stroke-width="1"
			fill="none"
		/>
		<text
			text-anchor={anchor($config.x.length, i)}
			dy="0.35em"
			font-size="12px"
			transform="translate({labelPlacement * Math.cos(thisAngleSlice)}, {labelPlacement *
				Math.sin(thisAngleSlice)})">{label}</text
		>
	{/each}
</g>
