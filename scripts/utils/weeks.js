// Gameweek ticks for the charts' x-axes: every other week, counted back from the latest,
// so the latest week always gets a label and a rule.
// weekTicks(16) -> [2, 4, ..., 16]; weekTicks(17) -> [1, 3, ..., 17]
export function weekTicks(latestGw) {
  const ticks = [];
  for (let gw = latestGw; gw >= 1; gw -= 2) ticks.unshift(gw);
  return ticks;
}
