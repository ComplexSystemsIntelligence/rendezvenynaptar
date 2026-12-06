/** A service worker regisztrációja: csak az éles építésben (fejlesztéskor a Vite szerverét nem zavarja). */
export function swRegisztral(): void {
  if (!import.meta.env.PROD || !("serviceWorker" in navigator)) return;
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch(() => {
      /* telepíthetőség nélkül is működik az oldal */
    });
  });
}
