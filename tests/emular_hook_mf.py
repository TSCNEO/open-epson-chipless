"""Instruction-level ARM experiment on virtual RAM only.
No USB access, firmware export, cache hardware or other peripheral emulation.
Run with Unicorn 2.1.4 and Capstone.
"""
import argparse, hashlib, json, struct, sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import (UC_ARM_REG_CPSR, UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR,
    UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_R4,
    UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7, UC_ARM_REG_R8, UC_ARM_REG_R9,
    UC_ARM_REG_R10, UC_ARM_REG_R11, UC_ARM_REG_R12)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import construir, descubrir, epson_rcx

REGS=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,
      UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,
      UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12,UC_ARM_REG_LR]
def word(x): return int(x,0) if isinstance(x,str) else x
def pack(x): return struct.pack('<I',x)
def execute_hook(prefix,cart,spec):
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
    u.mem_map(0x10000,0x30000)
    u.mem_write(0x10000,prefix)
    base=word(spec['crom3_base_ram'])
    u.mem_map(base, (len(cart)+4095)&~4095)
    u.mem_write(base,cart)
    start=0x10000+spec['hook']['offset_instr_trampolin']
    ptr=start+4
    hook=word(spec['hook']['va'])
    dest=word(spec['hook']['destino_original'])
    flush=word(spec['hook']['funcion_flush_dcache'])
    u.mem_map(dest&~4095,4096)
    u.mem_map(0x43000000,0x10000)
    u.reg_write(UC_ARM_REG_CPSR,0x13) # supervisor ARM
    u.reg_write(UC_ARM_REG_SP,0x43008000)
    initials={r:0x12000000+i for i,r in enumerate(REGS)}
    for r,v in initials.items():u.reg_write(r,v)
    u.mem_write(ptr,pack(hook))
    hook_bytes=construir.construir_hook(spec)
    u.mem_write(hook,hook_bytes)
    writes=[]; trace=[]; reached=[]
    def instruction(uc,address,size,user_data):
        if address==dest:
            reached.append(address);uc.emu_stop();return
        raw=struct.unpack('<I',uc.mem_read(address,4))[0]
        # CP15/cache synchronization is explicitly modeled as a no-op.
        # Track exact op/order/arguments; do not assert physical cache behavior.
        if (raw & 0x0f100010)==0x0e000010:
            trace.append({'address':hex(address),'opcode':hex(raw),'r0':hex(uc.reg_read(UC_ARM_REG_R0)),'r1':hex(uc.reg_read(UC_ARM_REG_R1))})
            uc.reg_write(UC_ARM_REG_PC,address+4)
    def write(uc,access,address,size,value,data):
        if base<=address<base+len(cart): writes.append((address,size,value&0xffffffff))
        elif not 0x43000000<=address<0x43010000: raise AssertionError('unexpected write outside RAM/stack')
    u.hook_add(UC_HOOK_CODE,instruction)
    u.hook_add(UC_HOOK_MEM_WRITE,write)
    u.emu_start(start,dest+4,count=2000)
    expected=[(word(p['va']),4,word(p['nuevo'])) for p in spec['parches']]
    assert reached==[dest], ('original service destination not reached',reached)
    assert writes==expected,(writes,expected)
    assert all(u.reg_read(r)==v for r,v in initials.items()), 'register corruption'
    assert u.reg_read(UC_ARM_REG_SP)==0x43008000,'stack imbalance'
    model=bytearray(cart)
    for a,s,v in expected: model[a-base:a-base+s]=pack(v)
    assert bytes(u.mem_read(base,len(cart)))==bytes(model),'unexpected RAM delta'
    assert len(trace)>=6,trace
    return {'written_words':len(writes),'reached_original_destination':True,'registers_restored':True,'stack_restored':True,
            'entire_cartridge_ram_exact':True,'cp15_instructions_modeled_noop':trace,
            'hook_sha256':hashlib.sha256(hook_bytes).hexdigest(),'ram_sha256_after':hashlib.sha256(model).hexdigest()}

def execute_presence(cart, spec, values, patched):
    """CPU-level presence function test with mocked hardware-register reads."""
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
    base=word(spec['crom3_base_ram'])
    u.mem_map(base,(len(cart)+4095)&~4095)
    u.mem_write(base,cart)
    u.mem_map(0x43000000,0x10000)
    u.mem_map(0x43100000,0x1000)
    end=0x43100000
    u.reg_write(UC_ARM_REG_CPSR,0x13)
    u.reg_write(UC_ARM_REG_SP,0x43008000)
    u.reg_write(UC_ARM_REG_LR,end)
    u.reg_write(UC_ARM_REG_R0,0)
    if patched:
        for p in spec['parches']:
            u.mem_write(word(p['va']),pack(word(p['nuevo'])))
    reads=[]
    def mock(uc,address,size,data):
        if address==end:
            uc.emu_stop();return
        if address in (0x41c2e048,0x41c2e03c,0x41c2e5d8):
            if address==0x41c2e5d8:
                register=uc.reg_read(UC_ARM_REG_R0)
                reads.append(register)
                uc.mem_write(uc.reg_read(UC_ARM_REG_R3),struct.pack('<H',values.get(register,0)))
            uc.reg_write(UC_ARM_REG_R0,0)
            uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE,mock)
    u.emu_start(0x41c2fc80,end+4,count=1000)
    assert u.reg_read(UC_ARM_REG_PC)==end
    assert u.reg_read(UC_ARM_REG_SP)==0x43008000
    return u.reg_read(UC_ARM_REG_R0),reads

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('official_rcx',type=Path)
    p.add_argument('--spec',type=Path,default=ROOT/'data/patches/xp240-241/mf22qa-draft.json')
    a=p.parse_args(); spec=json.loads(a.spec.read_text()); raw=epson_rcx.load_rcx(a.official_rcx)
    if hashlib.sha256(raw).hexdigest()!=spec['sha256_rcx_base']:raise SystemExit('wrong source hash')
    s=descubrir.analizar_estructura(raw)
    c=s['informe']['blocks'][0]['crom_containers'][2]['parts'][0]['data']
    construir.verificar_base(s['seg1'],construir.construir_hook(spec),spec)
    result=execute_hook(s['prefijo'],c,spec)
    cases=[
        ('present',{0x65:5,0x66:4,0x67:0,0x68:1},1),
        ('no_chip',{},0),
        ('wrong_register_66',{0x65:5,0x66:0},0),
        ('wrong_presence_bits',{0x65:5,0x66:4,0x67:0,0x68:0},0),
    ]
    result['presence_with_mocked_io']=[]
    for label,values,expected in cases:
        old,reads=execute_presence(c,spec,values,False)
        new,reads2=execute_presence(c,spec,values,True)
        assert old==expected and new==1,(label,old,new)
        assert reads==reads2
        result['presence_with_mocked_io'].append({'case':label,'stock':old,'patched':new,'mocked_reads':reads})
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
