/** Időpont mindig Europe/Budapest zónában, az eszköz zónájától függetlenül (mint a webes felületen). */
const FORMATUM = new Intl.DateTimeFormat("hu-HU", {
  timeZone: "Europe/Budapest",
  year: "numeric",
  month: "long",
  day: "numeric",
  weekday: "long",
  hour: "2-digit",
  minute: "2-digit",
});

export function idopont(iso: string): string {
  return FORMATUM.format(new Date(iso));
}
