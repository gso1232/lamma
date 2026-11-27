// Lamma kit · the two drawer dials, drawn as SVG (our own drawings; Phive's are Rive files we cannot ship).
// Server-side templates can produce the same markup; these helpers return it as a string.
//   seatsDial(taken, capacity)  a ring that fills with the share of seats taken, 12 ticks around it
//   timeDial(minutes)           a stopwatch whose wedge shows the length, out of 3 hours

export function seatsDial(taken, capacity) {
  const r = 30, c = 2 * Math.PI * r, f = capacity > 0 ? Math.min(1, taken / capacity) : 0;
  const ticks = Array.from({ length: 12 }, (_, i) => {
    const a = (i / 12) * 2 * Math.PI, s = Math.sin(a), k = Math.cos(a);
    return `<line x1="${(38.5 + s * 34).toFixed(2)}" y1="${(38.5 - k * 34).toFixed(2)}" x2="${(38.5 + s * 37).toFixed(2)}" y2="${(38.5 - k * 37).toFixed(2)}" stroke="currentColor" stroke-width="1.2"/>`;
  }).join("");
  return `<svg viewBox="0 0 77 77" role="img" aria-label="${taken} of ${capacity} seats taken">${ticks}`
    + `<circle cx="38.5" cy="38.5" r="${r}" fill="none" stroke="currentColor" stroke-opacity=".25" stroke-width="6"/>`
    + `<circle cx="38.5" cy="38.5" r="${r}" fill="none" stroke="currentColor" stroke-width="6" stroke-dasharray="${(c * f).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 38.5 38.5)"/></svg>`;
}

export function timeDial(minutes) {
  const f = Math.max(0, Math.min(1, minutes / 180)), a = f * 2 * Math.PI;
  const x = (38.5 + Math.sin(a) * 24).toFixed(2), y = (42 - Math.cos(a) * 24).toFixed(2);
  const wedge = f >= 1 ? `<circle cx="38.5" cy="42" r="24" fill="currentColor"/>` : `<path d="M38.5 42 L38.5 18 A24 24 0 ${f > .5 ? 1 : 0} 1 ${x} ${y} Z" fill="currentColor"/>`;
  return `<svg viewBox="0 0 77 77" role="img" aria-label="${minutes} minutes">`
    + `<circle cx="38.5" cy="42" r="28" fill="none" stroke="currentColor" stroke-width="1.6"/>`
    + `<rect x="33" y="4" width="11" height="6" fill="none" stroke="currentColor" stroke-width="1.6"/>`
    + `<line x1="38.5" y1="10" x2="38.5" y2="14" stroke="currentColor" stroke-width="1.6"/>${wedge}</svg>`;
}
