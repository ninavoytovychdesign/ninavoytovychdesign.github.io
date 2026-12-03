# Lab CSS for Focus round 2 (fz3). Appended to lab pages only.
CSS = r"""
/* ── Focus round 2: the scene takes the right half and lives ── */
.focus.fz3{ --glow:#B5D640; overflow:hidden; }
.focus.fz3::before{ content:""; position:absolute; z-index:-1; right:-10%; top:10%; width:60%; height:80%; pointer-events:none;
  background:radial-gradient(closest-side, var(--glow) 0%, transparent 70%); opacity:.14; filter:blur(40px); transition:background .9s var(--ease); }
@media (min-width:1024px){
  .focus.fz3 .focus-grid{ grid-template-columns:minmax(0,5fr) minmax(0,7fr); gap:40px; }
  .focus.fz3 .focus-card{ max-width:none; width:100%; }
  .focus.fz3 .focus-card [role="tabpanel"]{ gap:12px; }
  .focus.fz3 .fz-stage{ flex:1 1 0; min-height:440px; margin-bottom:8px; }
}
@media (min-width:1024px) and (max-width:1359px){ .focus.fz3 .fz-stage{ min-height:360px; } }
.fz-stage{ position:relative; display:flex; flex-direction:column; width:100%; --mx:0; --my:0; }
.fz-stage svg.fz{ display:block; width:100%; height:100%; flex:1 1 auto; overflow:visible; animation:fzdrift 9s ease-in-out infinite alternate; }
@media (max-width:1023px){ .fz-stage svg.fz{ aspect-ratio:640/440; height:auto; } }
@media (max-width:767px){ .focus-card .fz-stage{ margin-left:calc(50% - 50vw); margin-right:calc(50% - 50vw); padding:0 12px; width:auto; } .focus-card .fz-stage .fz-cap{ padding-left:12px; } }
.fz-cap{ margin-top:12px; font:400 12px/16px var(--mono); letter-spacing:2px; text-transform:uppercase; color:var(--w2); }
@keyframes fzdrift{ from{ transform:translate(0,0) } to{ transform:translate(0,-6px) } }
/* parallax layers answer the mouse: wires slowly, nodes faster */
.fz .fz-l{ transition:transform .6s var(--ease); }
.fz .fz-l.lines{ transform:translate(calc(var(--mx) * -6px), calc(var(--my) * -6px)); }
.fz .fz-l.nodes, .fz .fz-l.top{ transform:translate(calc(var(--mx) * -12px), calc(var(--my) * -12px)); }
.fz text{ font-family:var(--sans); font-size:13px; fill:var(--w1); }
.fz .fz-mono{ font-family:var(--mono); font-size:11px; letter-spacing:1px; fill:var(--w2); }
.fz .fz-mono.cnt{ font-size:12px; letter-spacing:2px; text-transform:uppercase; fill:var(--w1); }
.fz .fz-mono.desc{ font-family:var(--sans); font-size:13px; letter-spacing:0; fill:var(--w2); }
.fz .fz-mono.cap{ letter-spacing:2px; text-transform:uppercase; }
.fz .fz-mono.check{ opacity:0; transition:opacity .25s var(--ease); fill:var(--w1); }
.fz .fz-mono.check.on{ opacity:1; }
/* wires */
.fz .fz-w{ fill:none; stroke:rgba(255,255,255,.12); stroke-width:1.4; stroke-linecap:round; stroke-linejoin:round; vector-effect:non-scaling-stroke; transition:stroke .5s var(--ease), stroke-opacity .5s var(--ease); }
.fz .fz-w.thin{ stroke-width:1; }
.fz .fz-w.on{ stroke:var(--c, #fff); }
.fz .fz-w.loop.on{ stroke-dasharray:none; }
.fz.dimmed .fz-w.on:not(.flow){ stroke-opacity:.28; }
/* signal head */
.fz .fz-hd{ opacity:0; transition:opacity .2s; }
.fz .fz-hd.on{ opacity:1; }
.fz .fz-hd .hd-core{ fill:#fff; }
.fz .fz-hd .hd-glow{ fill:var(--c, #fff); opacity:.35; }
/* nodes */
.fz .fz-nd .ig{ opacity:0; transform:scale(.72); transform-box:fill-box; transform-origin:center; transition:opacity .35s var(--ease), transform .45s cubic-bezier(.2,1.4,.4,1); }
.fz .fz-nd.in .ig{ opacity:1; transform:none; }
.fz .fz-nd rect{ fill:#0B0B0F; stroke:rgba(255,255,255,.28); stroke-width:1; vector-effect:non-scaling-stroke; transition:fill .4s var(--ease), stroke .4s var(--ease), fill-opacity .4s var(--ease); }
.fz .fz-nd.root rect{ stroke:var(--w1); }
.fz .fz-nd.root text{ font-size:15px; font-weight:500; }
.fz .fz-nd.plus text{ font-size:22px; }
.fz .fz-nd.plus rect{ fill:#B5D640; stroke:#B5D640; }
.fz .fz-nd.plus text{ fill:#000; }
.fz .fz-nd.kid text, .fz .fz-nd.step text, .fz .fz-nd.more text{ font-size:12px; fill:var(--w2); }
.fz .fz-nd.lit rect{ fill:var(--c, #fff); fill-opacity:.16; stroke:var(--c, #fff); }
.fz .fz-nd.lit text{ fill:var(--w1); }
.fz .fz-nd.core rect{ stroke:var(--w1); }
.fz .fz-nd.core text{ text-anchor:start; }
.fz.dimmed .fz-nd:not(.lit) .ig{ opacity:.28; }
.fz .fz-nd.shake .ig{ animation:fzshake .5s var(--ease); }
@keyframes fzshake{ 0%,100%{ transform:translateX(0) } 20%{ transform:translateX(-4px) } 40%{ transform:translateX(4px) } 60%{ transform:translateX(-3px) } 80%{ transform:translateX(3px) } }
/* ring */
.fz .fz-ring{ opacity:0; transition:opacity .3s; }
.fz .fz-ring.in{ opacity:1; }
.fz .fz-ring .rg{ fill:none; stroke:rgba(255,255,255,.18); stroke-width:2; }
.fz .fz-ring .ra{ fill:none; stroke:var(--c, #6C58CE); stroke-width:2; stroke-linecap:round; transition:stroke .3s; }
/* colour wave */
.fz .fz-wave{ fill:none; stroke:var(--c, #fff); stroke-width:1.5; animation:fzwave 1.2s var(--ease) forwards; }
@keyframes fzwave{ from{ r:6px; opacity:.9 } to{ r:70px; opacity:0 } }
/* a11y */
.fz .back{ opacity:0; transition:opacity .4s, fill .5s var(--ease); }
.fz .back.in{ opacity:1; }
.fz .fz-tok{ opacity:0; transition:opacity .4s var(--ease); }
.fz .fz-tok.in{ opacity:1; }
.fz .fz-tok .sw{ stroke:rgba(255,255,255,.3); stroke-width:1; transition:fill .5s var(--ease); }
.fz .fz-tok .nm{ fill:var(--w1); font-size:12px; }
.fz .fz-tok .val{ font-size:10px; fill:var(--w2); text-transform:uppercase; }
.fz .fz-mono.cr{ fill:#B5D640; font-size:12px; letter-spacing:1.5px; text-transform:uppercase; }
.fz .fz-card{ opacity:0; transition:opacity .4s var(--ease); }
.fz .fz-card.in{ opacity:1; }
.fz .fz-card .cbg{ transition:fill .5s var(--ease), height .5s var(--ease), stroke .5s; stroke-width:1; vector-effect:non-scaling-stroke; }
.fz .fz-card .ct{ font-weight:500; transition:font-size .5s var(--ease), y .5s var(--ease), fill .5s var(--ease); }
.fz .fz-card .cs{ transition:font-size .5s var(--ease), y .5s var(--ease), fill .5s var(--ease); }
.fz .fz-card .cb{ transition:fill .5s var(--ease), y .5s var(--ease), width .5s var(--ease), height .5s var(--ease); }
.fz .fz-card .cbt{ font-weight:500; transition:font-size .5s var(--ease), x .5s var(--ease), y .5s var(--ease); }
.fz .fz-card.flash{ animation:fzflash .5s var(--ease); }
@keyframes fzflash{ 0%{ opacity:1 } 30%{ opacity:.55 } 100%{ opacity:1 } }
.fz .fz-focus{ fill:none; stroke:#B5D640; stroke-width:2; vector-effect:non-scaling-stroke; opacity:0; transition:opacity .2s, x .3s var(--ease), y .3s var(--ease), width .3s var(--ease), height .3s var(--ease); }
.fz .fz-focus.on{ opacity:1; }
.fz .fz-chip{ opacity:0; transition:opacity .4s; }
.fz .fz-chip.in{ opacity:1; }
.fz .fz-chip rect{ fill:none; stroke:rgba(255,255,255,.22); stroke-width:1; vector-effect:non-scaling-stroke; transition:stroke .3s, fill .3s; }
.fz .fz-chip text{ font-family:var(--mono); font-size:10px; letter-spacing:1px; text-transform:uppercase; fill:var(--w2); transition:fill .3s; }
.fz .fz-chip.on rect{ stroke:var(--w1); }
.fz .fz-chip.on text{ fill:var(--w1); }
@media (prefers-reduced-motion: reduce){
  .fz-stage svg.fz{ animation:none; }
  .fz *{ transition:none !important; animation:none !important; }
}
"""
