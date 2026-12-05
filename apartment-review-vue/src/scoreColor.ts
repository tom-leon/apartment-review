// Score → hue on the colour wheel: red, orange, yellow, lime, green.
const SCORE_HUES = [
  [0, 0],
  [40, 25],
  [60, 48],
  [80, 85],
  [100, 140],
] as const;

/** The colour for a score: its band sets the family, the exact number the shade within it. Kept soft, a hint and not a verdict. */
export function scoreColor(score: number) {
  const next = SCORE_HUES.findIndex(([stop]) => score <= stop) || 1;
  const [fromScore, fromHue] = SCORE_HUES[next - 1]!;
  const [toScore, toHue] = SCORE_HUES[next]!;
  const hue = fromHue + ((score - fromScore) / (toScore - fromScore)) * (toHue - fromHue);
  return `hsl(${hue.toFixed(1)} 40% 68%)`;
}
