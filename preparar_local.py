"""Gera um protótipo MF22QA em pasta nova, SEM executar atualizador nem acessar a impressora.
Uso: py -3 preparar_local.py "C:\\...\\FWF732TL_MF22QA.exe" --out-dir "C:\\...\\XP241_EXPERIMENTAL"
"""
import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import construir
import verificar
import epson_rcx

EXE_SHA='3e836124aa2dce2df8c7c64912bc0710c64386a5ba8ee43b49ee0249a2ad2c00'
RCX_SHA='142f6a5e60405dcce8689c793225d65c23d248a05fa2de1fdd78e2fed6b869b1'
OUT_RCX='89c57db4f35023892102857379aacc17f2b61be1d0244a3991c4fb90b85060f0'
OUT_EFU='8d7e1146d226b5a4611eb4404dd448cabaf7d4d226ea468e2f1f4cfd4fee06aa'
def sha(b): return hashlib.sha256(b).hexdigest()
def load_original(path):
    data=path.read_bytes()
    if sha(data)!=EXE_SHA:
        raise ValueError('EXE diferente da cópia oficial MF22QA utilizada na análise. Nenhuma alteração feita.')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:raise ValueError('CRC do pacote inválido')
        original_efu=z.read('FWF732TL/FWF732TL.efu')
    with zipfile.ZipFile(io.BytesIO(original_efu)) as z:
        if z.testzip() is not None:raise ValueError('CRC do EFU inválido')
        original_rcx=z.read('FWF732TL.rcx')
    if sha(original_rcx)!=RCX_SHA:raise ValueError('Hash RCX original não confere')
    return original_rcx

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('firmware',type=Path)
    p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args()
    if a.out_dir.exists():p.error('Pasta de saída já existe; use outra pasta para evitar sobrescrita.')
    spec=json.loads((ROOT/'data/patches/xp240-241/mf22qa-reviewed-offline.json').read_text(encoding='utf-8'))
    try:
        orig=load_original(a.firmware)
        gen,build=construir.construye(orig,spec,spec['version_declarada'],False,True)
        verdict=verificar.verifica(orig,gen,spec)
        if not verdict['correcto'] or not verdict['componentes_intactos'] or sha(gen)!=OUT_RCX:
            raise ValueError('Falha na verificação do RCX; nenhum firmware foi salvo.')
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED) as z:
            info=zipfile.ZipInfo('FWF732TL.rcx',date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644<<16
            # Keep POSIX-origin metadata identical across Windows and Linux.
            info.create_system=3
            z.writestr(info,gen)
        efu=stream.getvalue()
        # zlib versions can change ZIP compression bytes, so verify EFU contents as well.
        with zipfile.ZipFile(io.BytesIO(efu)) as z:
            assert z.testzip() is None and sha(z.read('FWF732TL.rcx'))==OUT_RCX
        a.out_dir.mkdir(parents=True,exist_ok=False)
        (a.out_dir/'FWF732TL_EXPERIMENTAL.rcx').write_bytes(gen)
        (a.out_dir/'FWF732TL_EXPERIMENTAL.efu').write_bytes(efu)
        summary={'build':build,'verificacao':verdict,'sha256_efu':sha(efu),'efu_igual_ao_ambiente_de_analise':sha(efu)==OUT_EFU,
                 'AVISO':'EXPERIMENTAL OFFLINE. NAO INSTALAR. Nenhum hardware acessado; aguarde plano de recuperacao e aprovacao.'}
        (a.out_dir/'resultado.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(json.dumps(summary,indent=2,ensure_ascii=False))
    except (ValueError,OSError,KeyError,zipfile.BadZipFile,AssertionError) as exc:
        p.exit(1,f'Erro: {exc}\n')

if __name__=='__main__': main()
