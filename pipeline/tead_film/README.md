# TEAD lipid-pocket inhibition — structure-accurate 3D animation

A ~3.5 minute narrated 3D animation of how a small molecule binds the **TEAD
central lipid (palmitate) pocket**, and what that does downstream.

Every molecular frame is rendered from **deposited crystallographic
coordinates**. Nothing is illustrative, stylised or inferred. No AI video
generation was used anywhere in this pipeline — at molecular scale those tools
produce photoreal footage with fabricated geometry, which for this audience is
worse than useless.

## Three corrections to the original brief

This video was requested as *"drug binding to the TED in the luciferase pocket
… how it is curing the cancer."* Three things there are wrong, and the film
corrects them explicitly rather than quietly animating around them:

| In the brief | Reality | Why it matters |
|---|---|---|
| "TED **receptor**" | **TEAD** — TEA/ATTS-domain **transcription factor** (TEAD1–4) | It is in the **nucleus**, not on the cell surface. A "receptor on a body" shot is an anatomical error. |
| "**luciferase** pocket" | the **central palmitate (lipid) pocket** | The 8×GTIIC-**luciferase reporter** is the *assay* used to measure TEAD activity. It is not a structural feature. There is no luciferase pocket. |
| "**curing** the cancer" | **ORR 16.6%**, DCR 86% (VT3989, phase 1/2) | Meaningful disease control in a near-uniformly fatal cancer. Not a cure. The repo's own T1–T4 gate would reject the "cure" claim. |

## The central finding, measured not asserted

The lipid pocket is **not** remote from the YAP interface — it lies directly
beneath it. Measured inside a single copy of PDB **3KYS** (chain C protein +
chain D YAP peptide), six residues contact the palmitate on one face and YAP on
the other:

| TEAD1 residue | → palmitate | → YAP |
|---|---|---|
| Val334 | 3.32 Å | 3.20 Å |
| Lys336 | 3.24 Å | 3.36 Å |
| Pro357 | 3.69 Å | 3.26 Å |
| Tyr361 | 3.29 Å | 2.90 Å |
| Phe365 | 4.18 Å | 3.46 Å |
| Leu369 | 4.13 Å | 3.42 Å |

The palmitate is a **structural keystone** propping up the YAP-binding surface.
That is why a buried pocket can control a protein–protein interface.

*Cross-validation:* Lys336 and Leu369 independently appear in the K-975 pocket
lining of **7CMM**, a different crystal form.

*Numbering:* 3KYS is offset **+15** from canonical TEAD1 (verified at 100.0%
identity over 206 residues). The palmitate at 3KYS residue 344 is canonical
**Cys359**.

## Structures used

| PDB | What | Role in the film |
|---|---|---|
| **3KYS** | Human YAP : TEAD1 | Hero structure — the only one with *both* palmitate and YAP |
| **7CMM** | TEAD1-YBD + K-975 | **Covalent** binding: 1.76 Å to Cys359 = a real C–S bond |
| **7CNL** | TEAD3 + VT105 (Vivace series) | **Non-covalent** binding: 3.75 Å to Cys368 |
| 5EMV | Palmitoylated TEAD2 | Confirms Cys380 palmitoylation |

Conserved palmitoylation cysteine: **TEAD1 Cys359 · TEAD2 Cys380 · TEAD3 Cys368**

## Build

```bash
# 1. narration (Piper, fully offline) — also rewrites act timings in scene.html
#    so the AUDIO drives the cut, never the reverse
python3 build_audio.py /path/to/en-us-ryan-high.onnx

# 2. frames (NGL + headless Chromium, deterministic: frame = f(t), no RAF)
node render.mjs --fps=25 --out=frames

# 3. mux
./assemble.sh tead_lipid_pocket.mp4
```

`--scale=2` on `render.mjs` renders 4K.

The Piper voice (~100 MB) is **not** vendored. Fetch it from the rhasspy/piper
GitHub release assets.

## Files

| File | Purpose |
|---|---|
| `facts.json` | Verified ground truth + provenance, incl. one **retracted** measurement |
| `narration.json` | Narration, one segment per act |
| `scene.html` | NGL scene; `window.setT(t)` renders any instant deterministically |
| `render.mjs` | Playwright frame capture over a local static server |
| `build_audio.py` | Piper TTS → measures durations → rewrites act boundaries |
| `assemble.sh` | ffmpeg mux to H.264 |
| `timing.json` | Measured per-act timings |
| `assets/*.cif` | Crystal structures as downloaded from RCSB |

## Honesty notes

- `facts.json` records a **retracted** figure: an early pass reported 34.2 Å
  between pocket and interface. That was an artefact of measuring palmitate in
  chain A against the YAP peptide bound to chain C. It is wrong and discarded.
- The NF2 association is **not** claimed. Patient numbers on active dosing
  schedules were too small to support it; responding NF2-wildtype tumours were
  Merlin-negative by IHC.
- Adverse events are stated on screen (albuminuria, oedema, fatigue).
