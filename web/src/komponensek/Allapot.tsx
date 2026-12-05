import type { Rendezveny } from "../api/kliens";

export const ALLAPOTNEV: Record<Rendezveny["allapot"], string> = {
  piszkozat: "Piszkozat", bekuldott: "Jóváhagyásra vár", jovahagyott: "Jóváhagyva",
  visszakuldott: "Visszaküldve", lemondott: "Lemondva",
};

/** Az állapot szövegesen is megjelenik, nem csak színnel (WCAG 1.4.1). */
export function AllapotCimke({ allapot }: { allapot: Rendezveny["allapot"] }) {
  return <span className={`allapot allapot--${allapot}`}>{ALLAPOTNEV[allapot]}</span>;
}
