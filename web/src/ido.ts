/**
 * Időpontok a felületen: megjelenítés és bevitel Europe/Budapest zónában (REQ-004).
 * A böngésző saját időzónája nem számít – egy Lisszabonban megnyitott naptár is budapesti időt mutat.
 */
export const ZONA = "Europe/Budapest";

const datumIdo = new Intl.DateTimeFormat("hu-HU", {
  timeZone: ZONA, year: "numeric", month: "long", day: "numeric", weekday: "short", hour: "2-digit", minute: "2-digit",
});
const ora = new Intl.DateTimeFormat("hu-HU", { timeZone: ZONA, hour: "2-digit", minute: "2-digit" });

export const megjelenit = (iso: string) => datumIdo.format(new Date(iso));
export const oraPerc = (iso: string) => ora.format(new Date(iso));

/** A zóna eltolása percben egy adott UTC-pillanatban (pl. +60 télen, +120 nyáron). */
function eltolas(utcMs: number): number {
  const reszek = Object.fromEntries(
    new Intl.DateTimeFormat("en-GB", {
      timeZone: ZONA, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit",
    }).formatToParts(new Date(utcMs)).map((p) => [p.type, p.value]),
  );
  const falido = Date.UTC(+reszek.year, +reszek.month - 1, +reszek.day, +reszek.hour, +reszek.minute, +reszek.second);
  return Math.round((falido - utcMs) / 60000);
}

const ketJegy = (n: number) => String(Math.abs(n)).padStart(2, "0");

/**
 * Egy `<input type="datetime-local">` értéke („2027-03-28T10:00”) budapesti faliidőként értelmezve,
 * ISO 8601 alakban, eltolással: „2027-03-28T10:00:00+02:00”.
 */
export function budapestiIso(falido: string): string {
  const [d, t] = falido.split("T");
  const [ev, ho, nap] = d.split("-").map(Number);
  const [h, p] = t.split(":").map(Number);
  const naiv = Date.UTC(ev, ho - 1, nap, h, p);
  let off = eltolas(naiv - eltolas(naiv) * 60000);
  off = eltolas(naiv - off * 60000);
  const elojel = off >= 0 ? "+" : "-";
  return `${d}T${ketJegy(h)}:${ketJegy(p)}:00${elojel}${ketJegy(Math.trunc(off / 60))}:${ketJegy(off % 60)}`;
}

/** ISO időpont → datetime-local mező értéke, budapesti faliidőben. */
export function falidoMezo(iso: string): string {
  const ms = new Date(iso).getTime();
  const helyi = new Date(ms + eltolas(ms) * 60000);
  return helyi.toISOString().slice(0, 16);
}

/** A nap kulcsa (ÉÉÉÉ-HH-NN) budapesti idő szerint – a havi nézet csoportosításához. */
export function napKulcs(iso: string): string {
  return new Intl.DateTimeFormat("sv-SE", { timeZone: ZONA }).format(new Date(iso));
}
