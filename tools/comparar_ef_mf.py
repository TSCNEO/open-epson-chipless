"""Read-only EF20J9 -> MF22QA comparison; NEVER authorizes a patch.
Requires user-supplied official firmware files and Capstone.
Ranks instruction-context matches; cross-module call semantics still need review.
"""
import argparse
import difflib
import json
import re
from pathlib import Path
import capstone
from capstone import arm
import epson_rcx
import descubrir

ROOT=Path(__file__).resolve().parents[1]
EF_SPEC=ROOT/'data/patches/xp243-245-247/ef20j9.json'
MF_SPEC=ROOT/'data/patches/xp240-241/mf22qa-draft.json'
BASE=0x41c2d000

def load(path, spec):
    raw=epson_rcx.load_rcx(path)
    if epson_rcx.digest(raw)!=spec['sha256_rcx_base']:
        raise ValueError(f'wrong official RCX hash for {path.name}')
    s=descubrir.analizar_estructura(raw)
    if s['version']!=spec['version_base']:
        raise ValueError('wrong version')
    c=s['informe']['blocks'][0]['crom_containers'][2]['parts'][0]['data']
    if epson_rcx.digest(c)!=spec['crom3_p0_sha256']:
        raise ValueError('wrong cartridge code hash')
    return c

def dis(data):
    md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM)
    md.detail=True; md.skipdata=True
    return {i.address:i for i in md.disasm(data,BASE) if i.id}

def imm_branch(i):
    if i is not None and i.group(capstone.CS_GRP_JUMP) or i is not None and i.group(capstone.CS_GRP_CALL):
        if i.operands and i.operands[0].type==arm.ARM_OP_IMM:
            return i.operands[0].imm
    return None

def token(i, agg, end):
    if i is None:return ('missing','')
    target=imm_branch(i)
    if target is not None:
        category='aggregator' if target==agg else 'local' if BASE<=target<end else 'external'
        return (i.mnemonic,category)
    # A PC relative literal can move without a change in semantic meaning.
    ops=re.sub(r'\[pc,\s*#-?0x[0-9a-f]+\]', '[pc, literal]', i.op_str)
    return (i.mnemonic,ops)

def context(map_, a, agg, end, radius=16):
    return [token(map_.get(a+4*i),agg,end) for i in range(-radius,radius+1)]

def matches(ef,mf,spec):
    em,mm=dis(ef),dis(mf)
    if ef!=mf:
        assert len(em)>100000 and len(mm)>100000, 'unexpected disassembly'
    agg=0x41c2fd34
    ef_end,mf_end=BASE+len(ef),BASE+len(mf)
    results=[]
    for patch in spec['parches']:
        a=int(patch['va'],0); ref=em.get(a)
        if ref is None or int.from_bytes(ref.bytes,'little')!=int(patch['original'],0):
            raise ValueError('reference opcode check failed at '+hex(a))
        target=imm_branch(ref)
        ref_tok=token(ref,agg,ef_end)
        before=context(em,a,agg,ef_end)
        candidates=[]
        for x in range(a-0x900,a+0x904,4):
            i=mm.get(x)
            if token(i,agg,mf_end)!=ref_tok: continue
            if target==agg and imm_branch(i)!=agg:continue
            after=context(mm,x,agg,mf_end)
            score=difflib.SequenceMatcher(None,before,after,autojunk=False).ratio()
            # compare sequence before and after independently; a branch alone is insufficient.
            left=difflib.SequenceMatcher(None,before[:16],after[:16],autojunk=False).ratio()
            right=difflib.SequenceMatcher(None,before[17:],after[17:],autojunk=False).ratio()
            candidates.append({'va':hex(x),'context_score':round(score,4),'left_score':round(left,4),'right_score':round(right,4),
                'delta_bytes':x-a,'target':hex(imm_branch(i)) if imm_branch(i) is not None else None,
                'original_opcode':hex(int.from_bytes(i.bytes,'little'))})
        candidates.sort(key=lambda c:(-c['context_score'],-min(c['left_score'],c['right_score']),abs(c['delta_bytes'])))
        results.append({'ef_va':hex(a),'ref_target':hex(target) if target is not None else None,
                        'candidates':candidates[:5],'review':'manual semantic review required'})
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ef_reference',type=Path)
    p.add_argument('mf_target',type=Path)
    a=p.parse_args()
    e=json.loads(EF_SPEC.read_text()); m=json.loads(MF_SPEC.read_text())
    ef,mf=load(a.ef_reference,e),load(a.mf_target,m)
    print(json.dumps({'status':'analysis_only','source_sha256':e['sha256_rcx_base'],
          'target_sha256':m['sha256_rcx_base'],'results':matches(ef,mf,e)},indent=2))
if __name__=='__main__': main()
