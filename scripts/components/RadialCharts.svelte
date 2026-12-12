<script>
    import { LayerCake, Svg } from 'layercake';
    import { groups, max, sum } from 'd3-array';
    import { flip } from 'svelte/animate';
    
    import RadialArcs from './RadialArcs.svelte';

    export let data;

    const positions = ['G', 'D', 'M', 'F'];
    // placeholder colors, one per position
    const colors = { G: '#61CD85', D: '#CCB760', M: '#DB9290', F: '#9093DB' };

    const positionDict = {
        G: 'Goalkeeper',
        D: 'Defenders',
        M: 'Midfielders',
        F: 'Forwards'
    }

    // 1. Clean up the rows (one row per team + position)
    $: chartData = data.map((d) => ({
        team: d.team,
        pos: d.pos,
        points: +d.points,
    }));

    // 2. Split them by team: [['Benford FC', [rows...]], ['Cheasle FC', [rows...]], ...]
    $: teams = groups(chartData, (d) => d.team).map(([team, rows]) => [
        team,
        // wedges go around the circle in pitch order: G, D, M, F
        positions.map((pos) => rows.find((r) => r.pos === pos)).filter(Boolean),
    ]);

    // Sorting: 'total' or a position key ('G', 'D', 'M', 'F'). Most points first.
    let sortBy = 'total';

    // After choosing a new sort, go back to the top so the new #1 is in view.
    // Jumps instead of scrolling smoothly for people who've asked for reduced motion.
    function setSort(key) {
        if (key === sortBy) return;
        sortBy = key;
        scrollToTop();
    }

    function scrollToTop() {
        const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    }

    function teamScore(rows, key) {
        return key === 'total'
            ? sum(rows, (r) => r.points)
            : rows.find((r) => r.pos === key)?.points ?? 0;
    }

    $: sortedTeams = [...teams].sort(
        (a, b) => teamScore(b[1], sortBy) - teamScore(a[1], sortBy) || a[0].localeCompare(b[0])
    );

    // Rank in the current sort. Teams with the same score share a rank (1, 2, 2, 4).
    $: ranks = new Map(
        sortedTeams.map(([team, rows]) => [
            team,
            1 + sortedTeams.filter(([, other]) => teamScore(other, sortBy) > teamScore(rows, sortBy)).length,
        ])
    );

    // 3. One shared max, so wedges are comparable across teams
    $: maxPoints = max(chartData, (d) => d.points);
</script>

<div class="legend-sticky">
    <!-- The legend doubles as the sort control: click a position to rank teams by it,
         click it again (or "All positions") to go back to total points. -->
    <p class="label">Sort teams by position:</p>
    <div class="legend" role="group" aria-label="Sort teams by position">
        <button
            type="button"
            class="legend-item"
            class:active={sortBy === 'total'}
            aria-pressed={sortBy === 'total'}
            on:click={() => setSort('total')}
        >
            All positions
        </button>
        {#each positions as p}
            <button
                type="button"
                class="legend-item"
                class:active={sortBy === p}
                class:faded={sortBy !== 'total' && sortBy !== p}
                aria-pressed={sortBy === p}
                on:click={() => setSort(sortBy === p ? 'total' : p)}
            >
                <span class="legend-chip" style="background-color: {colors[p]}"></span>
                {positionDict[p]}
            </button>
        {/each}
    </div>
</div>

<div class="small-multiples">
    <!-- keyed by team so each chart keeps its place and slides when the order changes -->
    {#each sortedTeams as [team, rows] (team)}
        <div class="team" animate:flip={{ duration: 400 }}>
            <h3>
                <span class="name"><span class="rank">{ranks.get(team)}</span> {team}</span>
                <span
                    class="score"
                    style="border-bottom-color: {sortBy === 'total' ? 'transparent' : colors[sortBy]}"
                >{Math.round(teamScore(rows, sortBy)).toLocaleString()} FPts</span>
            </h3>
            <div class="chart-inner">
                <!-- 4. Each team's own rows go in as `data` -->
                <LayerCake data={rows}>
                    <Svg>
                        <RadialArcs
                            value="points"
                            category="pos"
                            maxValue={maxPoints}
                            {colors}
                            highlight={sortBy === 'total' ? null : sortBy}
                        />
                    </Svg>
                </LayerCake>
            </div>
        </div>
    {/each}
</div>

<style>
    .small-multiples {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
        gap: 1.5rem;
    }
    h3 {
        margin: 0 0 0.25rem;
        font-size: 0.9rem;
        display: flex;
        justify-content: space-between;
        gap: 0.5rem;
        color: #181818;
    }
    .rank {
        display: inline-block;
        min-width: 1.4em;
        font-variant-numeric: tabular-nums;
        color: #181818;
    }
    .score {
        font-weight: 400;
        font-variant-numeric: tabular-nums;
        /* underlined in the sorted position's color; transparent for total points */
        border-bottom: 3px solid transparent;
        transition: border-color 0.3s;
        color: #3a3a3a;
    }
    .chart-inner {
        width: 100%;
        aspect-ratio: 1;
    }
    /* legend chips as buttons */
    .legend-item {
        display: inline-flex;
        align-items: center;
        gap: 0.35em;
        font: inherit;
        color: inherit;
        background: none;
        border: none;
        padding: 0.2em 0.6em;
        cursor: pointer;
        transition: opacity 0.3s;
    }
    .legend-item:hover {
        opacity: 1;
        text-decoration: underline;
    }
    .legend-item.active {
        font-weight: 800;
    }
    .legend-item.faded {
        opacity: 0.4;
    }
</style>
