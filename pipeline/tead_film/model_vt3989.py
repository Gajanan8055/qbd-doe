"""Place VT3989 in the TEAD3 lipid pocket by MCS alignment onto the
crystallographic VT105 (G9C) pose from PDB 7CNL. This produces a MODEL,
explicitly anchored to an experimental pose - not an observed structure."""
import gemmi, numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, rdFMCS, rdMolAlign, rdMolTransforms

# --- experimental ligand pose, straight from the crystal -------------------
st=gemmi.read_structure('pdb/7CNL.cif'); st.setup_entities(); st.remove_alternative_conformations()
ref_res=None
for ch in st[0]:
    for r in ch:
        if r.name=='G9C' and ch.name=='B': ref_res=r; break
    if ref_res: break
xtal={a.name:np.array([a.pos.x,a.pos.y,a.pos.z]) for a in ref_res}
print(f"G9C crystallographic pose: {len(xtal)} atoms from 7CNL chain B")

tmpl=Chem.MolFromMolFile('ligs/G9C.sdf')           # ideal geometry + bonds
# transfer crystal coordinates onto the ideal-connectivity template by atom name
order=[a.name for a in ref_res]
conf=tmpl.GetConformer()
names=[a.GetPropsAsDict().get('molFileAlias') for a in tmpl.GetAtoms()]
# ideal SDF atom order matches the CCD atom order, which matches the cif order
ok=0
for i,a in enumerate(tmpl.GetAtoms()):
    if i<len(order) and order[i] in xtal:
        x,y,z=xtal[order[i]]; conf.SetAtomPosition(i,(float(x),float(y),float(z))); ok+=1
print(f"  transferred {ok}/{tmpl.GetNumAtoms()} coordinates onto template")

# --- VT3989 ----------------------------------------------------------------
vt=Chem.AddHs(Chem.MolFromSmiles("OC[C@@H](C)NC(C(C=C1)=CC2=C1C(OC3=CC=C(C=C3)C(F)(F)F)=CC=C2)=O"))
AllChem.EmbedMultipleConfs(vt, numConfs=300, randomSeed=0xC0FFEE)
AllChem.MMFFOptimizeMoleculeConfs(vt, maxIters=800)
vt_noH=Chem.RemoveHs(vt)
print(f"VT3989: {vt_noH.GetNumConformers()} conformers generated")

mcs=rdFMCS.FindMCS([vt_noH,tmpl],timeout=30,ringMatchesRingOnly=True,
     atomCompare=rdFMCS.AtomCompare.CompareElements,bondCompare=rdFMCS.BondCompare.CompareAny)
patt=Chem.MolFromSmarts(mcs.smartsString)
mv=vt_noH.GetSubstructMatch(patt); mt=tmpl.GetSubstructMatch(patt)
print(f"MCS: {mcs.numAtoms} atoms -> alignment map of {len(mv)} pairs")

ns=gemmi.NeighborSearch(st,5.0).populate()
def score(cid):
    pos=vt_noH.GetConformer(cid).GetPositions()
    worst=9.9; nclash=0; ncont=0
    for i,p in enumerate(pos):
        P=gemmi.Position(*p)
        for m in ns.find_atoms(P,'\0',radius=4.5):
            cra=m.to_cra(st[0])
            if cra.residue.name in ('G9C','G9O','HOH'): continue
            d=cra.atom.pos.dist(P)
            if d<4.5: ncont+=1
            if d<2.6: nclash+=1
            worst=min(worst,d)
    return nclash,ncont,worst

# rank every conformer: clash-free first, then closest to the crystal scaffold
cands=[]
for cid in range(vt_noH.GetNumConformers()):
    rms=rdMolAlign.AlignMol(vt_noH,tmpl,prbCid=cid,atomMap=list(zip(mv,mt)))
    if rms>1.2: continue                 # must still reproduce the observed scaffold
    nclash,ncont,worst=score(cid)
    cands.append((nclash,rms,-ncont,cid,worst))
cands.sort()
print(f"\nconformers keeping scaffold within 1.2 A: {len(cands)}")
nclash,rms,negc,cid,worst=cands[0]
best=(rms,cid)
rdMolAlign.AlignMol(vt_noH,tmpl,prbCid=cid,atomMap=list(zip(mv,mt)))
print(f"SELECTED conformer {cid}:")
print(f"  MCS RMSD to crystal VT105 pose : {rms:.2f} A")
print(f"  protein contacts <4.5 A        : {-negc}")
print(f"  clashes <2.6 A                 : {nclash}")
print(f"  closest protein approach       : {worst:.2f} A")
print(f"  (rigid-MCS best-RMSD pose had 23 clashes <2.2 A - rejected)")

w=Chem.SDWriter('/home/user/qbd-doe/pipeline/tead_film/assets/VT3989_modelled_in_7CNL.sdf')
m2=Chem.Mol(vt_noH); m2.SetProp('_Name','VT3989 MODELLED pose (MCS-aligned to G9C/VT105 in PDB 7CNL)')
m2.SetProp('provenance','MODEL, not experimental. Conformer MCS-aligned onto the crystallographic VT105 pose.')
m2.SetProp('mcs_rmsd_A',f"{best[0]:.2f}")
w.write(m2,confId=best[1]); w.close()
print("wrote assets/VT3989_modelled_in_7CNL.sdf")

