"""Read-only regression tests. Real input is never rewritten; synthetic fixtures only."""
import copy
import hashlib
import json
import os
import sys
import unittest
import struct
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import construir
import verificar

class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = os.environ.get('MF22QA_OFFICIAL_RCX')
        if not source:
            raise unittest.SkipTest('Set MF22QA_OFFICIAL_RCX to the user-supplied official RCX for hardware-image tests')
        cls.path = Path(source)
        cls.original = cls.path.read_bytes()
        cls.spec = json.loads(construir.SPEC_POR_DEFECTO.read_text())
        cls.spec.update(version_base='20.26.MF22QA.FY16',
                        sha256_rcx_base=hashlib.sha256(cls.original).hexdigest())
    
    def test_full_mf_rejects_unreviewed_even_when_origin_zero(self):
        with self.assertRaisesRegex(ValueError, 'familia MF sin revision'):
            construir.construye(self.original, self.spec, '20.26.MF22QA.FY16', False)

    def test_full_mf_refuses_to_include_bootloader(self):
        spec = dict(self.spec, revision_hardware='approved')
        with self.assertRaisesRegex(ValueError, 'prohibe incluir bootloader'):
            construir.construye(self.original, spec, '20.26.MF22QA.FY16', True)

    def test_claimed_version_must_match_real_version(self):
        spec = dict(self.spec, version_base='20.25.EF20J9.FY16')
        with self.assertRaisesRegex(ValueError, 'version declarada'):
            construir.construye(self.original, spec, '20.25.EF20J9.FY16', False)

    def test_reviewed_spec_requires_explicit_offline_flag(self):
        p=ROOT/'data/patches/xp240-241/mf22qa-reviewed-offline.json'
        with self.assertRaisesRegex(ValueError, 'requiere --experimental-offline'):
            construir.construye(self.original,json.loads(p.read_text()),'20.26.ZZ99Z9.FY16',False)

    def test_wrong_original_hash_rejected(self):
        spec = dict(self.spec, sha256_rcx_base='0'*64)
        with self.assertRaisesRegex(ValueError, 'version base esperada'):
            construir.construye(self.original, spec, '20.26.MF22QA.FY16', False)

    def test_independent_verifier_rejects_unchanged_real_image(self):
        result = verificar.verifica(self.original, self.original, self.spec)
        self.assertFalse(result['correcto'])
        self.assertTrue(any('debe excluir el bootloader' in p for p in result['problemas']))
        self.assertTrue(any('sin revision' in p for p in result['problemas']))

class SyntheticVerifierTests(unittest.TestCase):
    def setUp(self):
        self.spec = {
          'version_base':'20.26.MF22QA.FY16','revision_estatica':'approved','revision_hardware':'pending',
          'layout':{'offset_seg1':0,'seg1_flash_offset':0,'prefijo_flash_inicio':0x10000,'prefijo_flash_fin':0x11000},
          'hook':{'offset_puntero_trampolin':0x104,'va':'0x10200','destino_original':'0x41111110','funcion_flush_dcache':'0x12340'},
          'parches':[{'va':'0x41222220','nuevo':'0xE3A00000'}]
        }
        source = bytearray(b'\xff' * 0x12000)
        struct.pack_into('<I',source,0x10104,0x41111110)
        payload = bytearray(source[0x10000:])
        struct.pack_into('<I',payload,0x104,0x10200)
        hook = construir.construir_hook(self.spec)
        payload[0x200:0x200+len(hook)] = hook
        self.old=b'\x0c'+bytes(source)+b'ZONE2'
        self.new=b'\x0c'+bytes(payload)+b'ZONE2'
        self.spec['sha256_rcx_base'] = hashlib.sha256(self.old).hexdigest()

    def fake_inspect(self, data, **kw):
        origin=0 if len(data)==len(self.old) else 0x10000
        n=len(data)-6
        return {'package':'20.26.MF22QA.FY16','rcx_sha256':hashlib.sha256(data).hexdigest(),
          'blocks':[{'zone':'Z_1','segments':[{'checksum16_ok':True},{'checksum16_ok':True,'sha1_ok':True,'flash_offset':origin,'size':n}], 'components':[], 'crom_containers':[]},
                    {'zone':'Z_2','offset':1+n,'size':5,'segments':[{'checksum16_ok':True}], 'crom_containers':[]}]}

    def check(self, data):
        with patch.object(verificar.epson_rcx,'inspect',self.fake_inspect):
            return verificar.verifica(self.old,data,self.spec)

    def test_synthetic_valid_delta(self):
        self.assertTrue(self.check(self.new)['correcto'])

    def test_unexpected_change_outside_prefix_rejected(self):
        x=bytearray(self.new); x[1+0x1800]^=1
        r=self.check(bytes(x))
        self.assertFalse(r['correcto'])
        self.assertIn('diferencias fuera de rangos autorizados en seg1',r['problemas'])

    def test_hook_tampering_rejected(self):
        x=bytearray(self.new); x[1+0x204]^=1
        self.assertIn('codigo o tabla del hook no coincide con spec',self.check(bytes(x))['problemas'])

    def test_pointer_tampering_rejected(self):
        x=bytearray(self.new); x[1+0x104]^=1
        self.assertIn('puntero generado no apunta al hook indicado',self.check(bytes(x))['problemas'])

    def test_z2_tampering_rejected(self):
        x=bytearray(self.new); x[-1]^=1
        self.assertIn('la zona Z_2 no es identica al original',self.check(bytes(x))['problemas'])

if __name__=='__main__':
    unittest.main(verbosity=2)
