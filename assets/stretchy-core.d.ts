/* Types for stretchy-core.js as an ES module.
   python scripts/add_core.py --module src/lib/stretchy-core.js writes this file next to the module
   (src/lib/stretchy-core.d.ts), so a strict TypeScript project without allowJs type-checks the import. */

export declare const $: <E extends Element = HTMLElement>(selector: string, root?: ParentNode) => E | null;
export declare const $$: <E extends Element = HTMLElement>(selector: string, root?: ParentNode) => E[];
export declare const clamp: (v: number, min: number, max: number) => number;
export declare const lerp: (a: number, b: number, t: number) => number;
/** prefers-reduced-motion: reduce. On a server it is { matches: true }, so nothing animates. */
export declare const RM: MediaQueryList | { readonly matches: boolean };

export declare const DAMPING_PRESETS: { readonly soft: number; readonly bouncy: number; readonly stretchy: number };
export type DampingPreset = keyof typeof DAMPING_PRESETS;
/** Global damping multiplier read on every tick: above 1 calmer, below 1 bouncier. */
export declare let dampingScale: number;
export declare function setDampingScale(scale: number | DampingPreset): void;
/** v1 name of setDampingScale, same meaning. */
export declare const setBounce: typeof setDampingScale;

export interface SpringConfig { k: number; c: number }
export interface SpringOptions {
  k?: number;
  c?: number;
  /** Rests within eps of the target and under 20 × eps per second: 0.05 px springs that only draw, ~0.5 px springs whose onRest drives logic, 0.001 for 0..1 springs. */
  eps?: number;
  /** Label used in test reports (scripts/check_page.py). */
  name?: string;
  onUpdate?: (x: number, v: number) => void;
  onRest?: () => void;
}
export declare class Spring {
  constructor(x0: number, options?: SpringOptions);
  x: number;
  v: number;
  t: number;
  k: number;
  c: number;
  eps: number;
  name: string;
  /** Truthy while animating. */
  raf: number;
  /** Retarget, keeping velocity. Passing k / c changes them for later calls too. */
  to(target: number, options?: Partial<SpringConfig>): this;
  /** Jump without animation: calls onUpdate(x, 0), never onRest. */
  set(x: number): void;
  /** Follow a pointer: position and target become x, velocity becomes v. */
  drag(x: number, v: number): void;
  /** Add an impulse and ring back to the target (no-op under reduced motion). */
  kick(v: number): void;
  /** Halt where it is, keeping x, v and the target. */
  stop(): void;
}

export interface EdgePair { set(a: number, b: number): void; to(a: number, b: number): void; stop(): void }
export declare function edgePair(
  draw: (start: number, end: number) => void,
  options?: { fast?: SpringConfig; slow?: SpringConfig; name?: string }
): EdgePair;

export declare const resyncs: Array<() => void>;
/** Run f on resize and after fonts load; returns a function that unregisters it. */
export declare const onResync: (f: () => void) => () => void;
export declare const resyncAll: () => void;

export interface Segmented {
  select(i: number, anim?: boolean, notify?: boolean): void;
  readonly index: number;
  destroy(): void;
}
export declare function makeSegmented(
  root: Element,
  options?: { attr?: string; initial?: number; onChange?: (i: number, button: HTMLElement) => void }
): Segmented;

export interface Accordion {
  open(i: number): void;
  close(i: number): void;
  toggle(i: number): void;
  readonly openIndexes: number[];
  single: boolean;
  destroy(): void;
}
export declare function makeAccordion(
  root: Element,
  options?: { single?: boolean; initial?: number | number[]; gap?: number; squash?: boolean; onChange?: (openIndexes: number[]) => void }
): Accordion;

export declare const volumeScale: (v: number, k?: number, lo?: number, hi?: number) => number;
export declare function alongVelocity(vx: number, vy: number, options?: { max?: number; div?: number; thin?: number }): string;
export declare const edgeBulge: (v: number, k?: number, max?: number) => number;
export declare const rightEdgePath: (w: number, h: number, b: number) => string;
export declare const topEdgePath: (w: number, h: number, r: number, b: number, extra?: number) => string;
export declare function flipReorder(els: HTMLElement[], mutate: () => void): void;

export interface ThrowOptions {
  container: HTMLElement;
  fromEl: HTMLElement;
  toEl: HTMLElement;
  background?: string;
  duration?: number;
  arc?: number;
  endSize?: number;
  startRadius?: number;
  pad?: number;
  onArrive?: () => void;
}
export declare function throwTo(options: ThrowOptions): void;
export declare function replayClass(el: Element, cls: string): void;
