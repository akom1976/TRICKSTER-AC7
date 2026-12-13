"""Test on a pinned checkout in a temporary directory, with no network or EFI access."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from verify import KIT, run, verify

def test(root, compiler):
    run([])
    files = json.loads((KIT / 'selected.json').read_text())
    if len(files) != 182:
        raise ValueError("Unexpected source manifest")
    with tempfile.TemporaryDirectory(prefix='ac7-') as tmp:
        dst = Path(tmp)
        for name, expected in files.items():
            verify(root/name, expected)
            (dst/name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(root/name, dst/name)
        for patch in ('llw7.patch','test_park.patch'):
            subprocess.run(['git','apply',str(KIT/patch)], cwd=dst, check=True)
        for name, expected in json.loads((KIT/'patched.json').read_text()).items():
            verify(dst/name, expected)
        verify(dst/'tests/awdl_tx_park.py','9fe2ee462fd20e341b484905312f8ab707b6d9484f7208907ab966b047c1628f')
        shutil.copyfile(KIT/'TRMLLW7.hpp',dst/'include/TRMLLW7.hpp')
        output=dst/'test'
        subprocess.run([compiler,'-std=c++14','-fsanitize=address,undefined','-I',str(dst/'include'),str(KIT/'test.cpp'),'-o',str(output)],check=True)
        env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1')
        subprocess.run([str(output)],check=True,env=env)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('--compiler',default='c++')
    args=parser.parse_args()
    test(args.source,args.compiler)
