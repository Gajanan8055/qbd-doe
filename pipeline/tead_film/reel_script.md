# TEAD reel — 90 s, 9:16, shot script
Format matched to the reference clip (Milestone Molecules, KRAS G12C / sotorasib,
94 s, 720×1280, 30 fps): AI-generated cinematic metaphor, burned-in captions,
one sentence per shot.

**Read this first.** In the reference, every piece of molecular geometry is
invented — the protein is a featureless glossy ball, the drug is a gold key, the
pocket opens as a crack. That is a deliberate choice: the metaphor is the point.
This script keeps that grammar, and keeps every *claim* checkable. Shots are
marked:

- `[M]` metaphor — generated imagery, no structural claim, nothing measured
- `[R]` real — rendered from PDB coordinates, carries an on-screen provenance chip

Narration ≈ 175 words. Numbers are sourced in `facts.json`.

---

### Act 1 — the locksmith (0:00–0:12)

**1. [M]** *Workshop, a locksmith turning a brass key to the light.*
> There's no lock you can't open — if you can find the keyhole.

**2. [M]** *A molecule turns above an open palm, gold, weightless.*
> Chemists are locksmiths for the body. Their keys are molecules.

**3. [M]** *A smooth teal sphere, drifting, unmarked.*
> But some locks have no keyhole at all.

---

### Act 2 — the broken switch (0:12–0:34)

**4. [M]** *Inside a cell. A pulse travels in, a light flicks on, then off.*
> In a healthy cell, a switch called TEAD turns growth on — then off again.

**5. [M]** *The off-signal fails. The light stays burning.*
> When the brake is lost, the switch jams on.

**6. [M]** *Partner protein floods the nucleus, settles onto the switch.*
> Its partner YAP floods in, and the growth genes never stop firing.

**7. [M]** *Cells dividing, crowding the frame, no pause between.*
> That endless growing is the cancer.

**8. [M]** *Two broad surfaces pressed flat together — nothing to grip.*
> And where they meet, the surface is flat and wide. No drug can wedge itself in.

---

### Act 3 — the secret door (0:34–0:56)

**9. [M]** *Camera pushes through the sphere's shell into a dark interior cavity.*
> But TEAD was hiding something — inside itself.

**10. [R]** *3KYS. The palmitate in its buried channel. Chip: PDB 3KYS.*
> It takes a fat molecule and attaches it to its own core. A pocket, sealed from view.

**11. [R]** *Cys359 lights up on the pocket wall. Chip: TEAD1 Cys359 · conserved TEAD1–4.*
> At the back of that pocket sits a cysteine — the same one in all four TEADs.

**12. [M]** *A key slides into the dark and seats itself. Gold light from the seam.*
> A small molecule can slip in there and hold on.

**13. [R]** *K-975 covalent bond. Chip: 7CMM · C–S 1.76 Å.*
> One kind of key bonds to that cysteine and never lets go.

**14. [R]** *VT3989 modelled pose. Chip: MODELLED POSE — NOT EXPERIMENTAL.*
> Another simply fills the pocket and stays.

---

### Act 4 — why it works (0:56–1:12)

**15. [R]** *Six residues, palmitate on one face, YAP on the other. Chip: 3KYS chain C+D.*
> The fat molecule was never decoration. Six residues touch it on one side and YAP on the other.

**16. [M]** *A keystone pulled from an arch; the span sags.*
> Take it out, and the grip on YAP loosens.

---

### Act 5 — the clinic, honestly (1:12–1:30)

**17. [M]** *A scan room, quiet. A chest scan on glass.*
> In the first human trial, in mesothelioma and other solid tumours —

**18. [M]** *Two figures rise on screen, held.*
> — tumours shrank in 16.6% of patients, and disease was controlled in 86%.

**19. [M]** *Hold on the second number. Then a caption card, no voice.*
> CAPTION ONLY: Disease control. Not a cure.

**20. [M]** *The sealed sphere, one seam of light along it.*
> A pocket no one was meant to find — and the first way in.

**21.** *End card.*
> CAPTION ONLY: VT3989 potency is published only as IC50 < 100 nM — an upper
> bound, not a measurement. No source reports 10 nM.

---

## Fact check

| Claim in script | Source |
|---|---|
| TEAD auto-palmitoylates at a conserved cysteine | 3KYS, 7CMM, 5EMV, 7CNL, 8CAA, 8P0M |
| Cys359 TEAD1 / 380 TEAD2 / 368 TEAD3 / 367 TEAD4 | measured from those entries |
| K-975 covalent, C–S 1.76 Å | 7CMM, measured |
| VT3989 pose | MODELLED — MCS onto VT105/G9C, clash-filtered |
| Six residues bridge palmitate and YAP | 3KYS chain C + D, measured, all six < 4.2 Å both faces |
| 16.6% ORR, 86% DCR | first-in-human VT3989 data |
| IC50 < 100 nM, censored | ChEMBL5918560, patent CHEMBL5729264, Dual-Glo assay |

## Deliberately NOT said
- "cures cancer" — the data is disease control
- any point-value IC50, 10 nM included — the only published value is a `<` bound
- "receptor" — TEAD is a nuclear transcription factor
- "luciferase pocket" — luciferase is the reporter assay, not a site on the protein
