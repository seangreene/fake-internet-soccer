<script>
    import { LayerCake, Svg } from 'layercake';
    import { groups, max, sum } from 'd3-array';
    import { flip } from 'svelte/animate';
    
    import RadialArcs from './RadialArcs.svelte';
    import Legend from './Legend.svelte';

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
        avgStarters: +d.avg_starters, // average starters at this position per gameweek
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

    // Average formation, written defenders-midfielders-forwards (keeper left out), e.g. "4.8-2.9-2.3"
    function formation(rows) {
        return ['D', 'M', 'F']
            .map((pos) => (rows.find((r) => r.pos === pos)?.avgStarters ?? 0).toFixed(1))
            .join('-');
    }

    // A position's share of the team's total points, as a whole-number percent
    function share(rows, key) {
        const total = sum(rows, (r) => r.points);
        return total ? Math.round((teamScore(rows, key) / total) * 100) : 0;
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

    // Legend items: "All positions" (no chip) first, then one per position
    $: legendItems = [
        { key: 'total', label: 'All positions' },
        ...positions.map((p) => ({ key: p, label: positionDict[p], color: colors[p] })),
    ];

    // Clicking the selected position again goes back to all positions
    function onLegendSelect(e) {
        const key = e.detail;
        setSort(key === sortBy && key !== 'total' ? 'total' : key);
    }

    // 3. One shared max, so wedges are comparable across teams
    $: maxPoints = max(chartData, (d) => d.points);
</script>

<div class="legend-sticky">
    <!-- The legend doubles as the sort control: click a position to rank teams by it,
         click it again (or "All positions") to go back to total points. -->
    <p class="label"><span class="action-word"></span> to sort teams by:</p>
    <Legend
        items={legendItems}
        interactive
        selected={sortBy}
        label="Sort teams by position"
        on:select={onLegendSelect}
    />
</div>

<div class="small-multiples">
    <!-- keyed by team so each chart keeps its place and slides when the order changes -->
    {#each sortedTeams as [team, rows], i (team)}
        <div class="team" animate:flip={{ duration: 400 }}>
            <h3>
                <span class="name"><span class="rank">{ranks.get(team)}</span> {team}</span>
                <span
                    class="score"
                    style="border-bottom-color: {sortBy === 'total' ? 'transparent' : colors[sortBy]}"
                >{Math.round(teamScore(rows, sortBy)).toLocaleString()}{#if sortBy !== 'total'} · {share(rows, sortBy)}%{/if}</span>
            </h3>
            <p class="formation">Avg. formation {formation(rows)}</p>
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
