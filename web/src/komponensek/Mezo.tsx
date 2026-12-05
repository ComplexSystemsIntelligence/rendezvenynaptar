import { useId, type InputHTMLAttributes, type ReactNode } from "react";

interface Props extends InputHTMLAttributes<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement> {
  cimke: string;
  hiba?: string;
  sugo?: string;
  tobbsoros?: boolean;
  children?: ReactNode; // <option>-ok, ha választólista
}

/**
 * Címkézett mező hibaüzenettel. WCAG 2.2: a címke programozottan kapcsolódik (1.3.1),
 * a hiba szövegesen megjelenik és a mezőhöz kötött (3.3.1, aria-describedby), aria-invalid jelzi.
 */
export function Mezo({ cimke, hiba, sugo, tobbsoros, children, ...mezo }: Props) {
  const id = useId();
  const leiras = [sugo && `${id}-sugo`, hiba && `${id}-hiba`].filter(Boolean).join(" ") || undefined;
  const kozos = { id, "aria-invalid": hiba ? true : undefined, "aria-describedby": leiras, ...mezo };
  return (
    <div className={hiba ? "mezo mezo--hibas" : "mezo"}>
      <label htmlFor={id}>
        {cimke}
        {mezo.required && <span aria-hidden="true"> *</span>}
      </label>
      {sugo && <p id={`${id}-sugo`} className="sugo">{sugo}</p>}
      {children ? (
        <select {...(kozos as InputHTMLAttributes<HTMLSelectElement>)}>{children}</select>
      ) : tobbsoros ? (
        <textarea rows={4} {...(kozos as InputHTMLAttributes<HTMLTextAreaElement>)} />
      ) : (
        <input {...(kozos as InputHTMLAttributes<HTMLInputElement>)} />
      )}
      {hiba && <p id={`${id}-hiba`} className="hiba">{hiba}</p>}
    </div>
  );
}
