<!--
  @component
  Reusable color legend.

  items:       [{ key, label, color }]. Leave `color` out for an item with no chip (e.g. "All").
  interactive: false = a plain legend; true = each item is a button that fires on:select with its key.
  selected:    key of the selected item. Its label goes bold; a chip-less item is also underlined.
  fadeOthers:  when the selected item has a color, fade the other colored items (as the charts do).
  label:       accessible name for the group, e.g. "Sort teams by position".

  <Legend items={…} />                                                  // plain legend
  <Legend items={…} interactive selected={key} on:select={(e) => …} />   // as a control
-->
<script>
  import { createEventDispatcher } from 'svelte';

  export let items = [];
  export let interactive = false;
  export let selected = null;
  export let fadeOthers = true;
  export let label = 'Legend';

  const dispatch = createEventDispatcher();

  $: selectedItem = items.find((it) => it.key === selected);
  $: isFaded = (it) =>
    fadeOthers && !!selectedItem?.color && !!it.color && it.key !== selected;
</script>

<div class="legend" role={interactive ? 'group' : null} aria-label={label}>
  {#each items as it (it.key)}
    {#if interactive}
      <button
        type="button"
        class="legend-item"
        class:active={it.key === selected}
        class:faded={isFaded(it)}
        class:no-chip={!it.color}
        aria-pressed={it.key === selected}
        on:click={() => dispatch('select', it.key)}
      >
        {#if it.color}<span class="legend-chip" style="background-color: {it.color}"></span>{/if}
        {it.label}
      </button>
    {:else}
      <span class="legend-item" class:no-chip={!it.color}>
        {#if it.color}<span class="legend-chip" style="background-color: {it.color}"></span>{/if}
        {it.label}
      </span>
    {/if}
  {/each}
</div>
