"""TRICKSTER R28-A. Pinned upstream comparison. Build only."""
import os,sys,hashlib,subprocess,tempfile,platform,plistlib,json,traceback,re
from pathlib import Path
KIT=Path(__file__).resolve().parent
PIN='a958c9c77cba34aaf11767e932339cdf1c849277'
TREE='f265a25ff4d842c21d29e46ccb901f263f5828b8'
ACK='7d7bcfec3087e6afa560fa3ef33acd1c56e94c6a'
URL='https://github.com/retropineaple/ForbiddenItlwm.git'
def need(x,msg):
    if not x: raise ValueError(msg)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def selected(src):
    refs=json.loads((KIT/'selected.json').read_text())
    need(len(refs)==182,'Invalid reference count')
    for name,h in refs.items():
        f=src/name
        need(f.is_file() and not f.is_symlink() and sha(f)==h,'Selected file mismatch '+name)
    return len(refs)
def verify_kit():
    for line in (KIT/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1)
        need(sha(KIT/n)==h,'Kit checksum mismatch '+n)
def audit(t):
    need(t['target']=='tahoe' and t['slots']==t['matches']==len(t['entries'])==568 and not t['failures'],'AWDL ABI')
    need(all(r['match'] and r['actual']==r['expected'] and int(r['slot'],16)==8*i for i,r in enumerate(t['entries'])),'ABI rows')
    need(int(t['controller_factory_slot'],16)==0xdd8,'Controller ABI')
SDK_URL='https://github.com/acidanthera/MacKernelSDK.git'
SDK_PREFIX='3f75008'
def prepare_sdk(src,git,note):
    sdk=src/'MacKernelSDK'
    need(not sdk.exists() and not sdk.is_symlink(),'SDK directory already exists')
    note('Retrieving MacKernelSDK',SDK_PREFIX)
    git('clone','--no-checkout','--no-tags',SDK_URL,'MacKernelSDK')
    def query(*args):
        return git('-C','MacKernelSDK',*args,read=True)
    ids=query('rev-parse','--disambiguate='+SDK_PREFIX).splitlines()
    need(len(ids)==1 and re.fullmatch(SDK_PREFIX+'[0-9a-f]{33}',ids[0]),'SDK prefix absent or ambiguous')
    rev=ids[0]
    need(query('cat-file','-t',rev)=='commit','SDK object type')
    git('-C','MacKernelSDK','checkout','-q','--detach',rev)
    need(query('rev-parse','HEAD')==rev and not query('status','--porcelain'),'SDK checkout mismatch')
    note('MacKernelSDK commit',rev,'tree',query('rev-parse','HEAD^{tree}'))
    for name in ('Headers/libkern/libkern.h','Headers/mach/mach_types.h','Headers/mach/kmod.h','Library/x86_64/libkmod.a'):
        f=sdk/name
        need(f.is_file() and f.stat().st_size>0,'Missing SDK input '+name)
        note(name,sha(f))
    return rev
def run(out,log):
    def note(*a):
        print(*a,flush=True)
        with log.open('a') as f:print(*a,file=f)
    note('R28A_FIX1 LLW7 • build only',platform.system(),platform.machine(),sys.version)
    verify_kit()
    need(sys.version_info>=(3,9) and not sys.flags.optimize,'Python 3.9+ without -O')
    need(platform.system()=='Darwin' and platform.machine()=='x86_64','Intel Mac required')
    env=dict(os.environ,PYTHONOPTIMIZE='',PYTHONDONTWRITEBYTECODE='1',PYTHONUNBUFFERED='1',ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1')
    for key in list(env):
        if key.startswith(('GIT_','FORBIDDEN_')) or key in ('PYTHONPATH','PYTHONHOME'):del env[key]
    env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT='0',GIT_ALLOW_PROTOCOL='https')
    src=out/'upstream'
    src.mkdir()
    def cmd(*args,read=False):
        with log.open('a') as f:
            print(*args,file=f,flush=True)
            result=subprocess.run(args,cwd=src,env=env,check=True,stdout=subprocess.PIPE if read else f,stderr=f,text=True)
            return result.stdout.strip() if read else None
    def git(*args,read=False):
        return cmd('/usr/bin/git','-c','core.hooksPath=/dev/null','-c','core.autocrlf=false',*args,read=read)
    need(cmd('/usr/bin/sw_vers','-buildVersion',read=True)=='25G342','Unexpected macOS build')
    note(cmd('/usr/bin/xcrun','clang++','--version',read=True))
    git('init','-q')
    note('Fetching pinned upstream commit',PIN)
    try:git('fetch','--no-tags',URL,PIN)
    except subprocess.CalledProcessError:
        git('fetch','--no-tags',URL,'refs/heads/0.8.0-on-beta4')
    need(git('rev-parse','--verify',PIN+'^{commit}',read=True)==PIN,'Pinned commit missing')
    need(git('rev-parse',PIN+'^{tree}',read=True)==TREE,'Git tree mismatch')
    git('merge-base','--is-ancestor',ACK,PIN)
    logids=git('rev-list',PIN,read=True).splitlines()
    note('5fab8c7 in ancestry',any(i.startswith('5fab8c7') for i in logids),'informational only')
    note('Tree verified',TREE,'ACK ancestor',ACK)
    git('checkout','-q','--detach',PIN)
    need(git('rev-parse','HEAD',read=True)==PIN and not git('status','--porcelain',read=True),'Checkout mismatch')
    note('Selected files verified',selected(src))
    sdk_rev=prepare_sdk(src,git,note)
    need(sdk_rev=='3f750085caa17ec3a7880f11c11bf4f48cd6a164','SDK revision')
    git('apply','--check',KIT/'llw7.patch')
    git('apply',KIT/'llw7.patch')
    header=src/'include/TRMLLW7.hpp'
    need(not header.exists(),'Conflicting header')
    header.write_bytes((KIT/'TRMLLW7.hpp').read_bytes())
    for name,h in json.loads((KIT/'patched.json').read_text()).items():
        need(sha(src/name)==h,'Patched file mismatch '+name)
    note('R28A_FIX1 LLW7 patch',sha(KIT/'llw7.patch'),'header',sha(header))
    cmd('xcrun','clang++','-std=c++14','-I',src/'include',KIT/'test.cpp','-o',out/'llw7test')
    cmd(out/'llw7test')
    git('apply','--check',KIT/'test_park.patch')
    git('apply',KIT/'test_park.patch')
    need(sha(src/'tests/awdl_tx_park.py')=='9fe2ee462fd20e341b484905312f8ab707b6d9484f7208907ab966b047c1628f','Unexpected test source')
    note('Test harness patch',sha(KIT/'test_park.patch'))
    note('Native AWDL suite')
    cmd(sys.executable,'-B','tools/test_awdl.py')
    target=out/'build'
    note('Build Tahoe')
    cmd(sys.executable,'-B','tools/build.py','--target','tahoe','--out',target,'-j','4')
    cmd(sys.executable,'-B','tools/abi/audit_vtable.py','--target','tahoe','--build',target,'--out',target,'--lifecycle-overrides')
    table=json.loads((target/'compiled-vtable-audit.json').read_text())
    audit(table)
    note('Upstream compiled AWDL ABI 568/568; factory 0xdd8')
    ref=json.loads((KIT/'reference.json').read_text())
    need(len(ref)==568,'Baseline reference')
    changes=[e['slot'] for e,x in zip(table['entries'],ref) if e['actual']!=x[1]]
    note('Compiled symbol changes vs AC7',changes)
    sys.path.insert(0,str(KIT))
    import native
    kc=Path('/System/Library/KernelCollections/BootKernelExtensions.kc').read_bytes()
    need(hashlib.sha256(kc).hexdigest()=='9bb053cf695957c13ce4b5497490b1f24ab69fea1cdeed57138580a8235ba840','Kernel collection changed')
    check=native.compare(kc,0,ref)
    need(check['counts']=={'match':568},'Native base mismatch')
    note('Native 25G342 AWDL base 568/568',check['factory'],'LLW ABI not certified')
    bundle=target/'ForbiddenItlwm.kext'/'Contents'
    plist=bundle/'Info.plist'; meta=plistlib.loads(plist.read_bytes())
    binary=bundle/'MacOS'/'ForbiddenItlwm'
    need(meta['CFBundleIdentifier']=='com.retropineaple.ForbiddenItlwm' and meta['CFBundleExecutable']==binary.name,'Bundle identity')
    note('Bundle identity',meta['CFBundleIdentifier'])
    data=binary.read_bytes()
    for key in (b'forbidden-0.7.0-beta.4',b'ItlwmLLWActive',b'ItlwmAWDLUmi',b'ITLAWDLCoexRtgShare',b'-trmllw7',b'TRMLLW7Enabled',b'TRMLLW7OK'):
        need(key in data,'Missing '+str(key))
    need(b'TRMUMIShadowB' not in data and b'ITLAWDLUmiLedgerHistory' not in data,'Unexpected TRICKSTER markers')
    ids=re.findall(r'UUID: ([0-9A-Fa-f-]{36}) \(x86_64\)',cmd('xcrun','dwarfdump','--uuid',binary,read=True))
    need(len(ids)==1 and ids[0].upper()!='F92A422F-2744-3F2A-B28A-596E278304E9','Unexpected UUID')
    need(ids[0].upper()!='2D3E632E-6ACA-37C6-99D3-31FBC6AF4E36' and not changes,'UUID or ABI mismatch')
    proof=dict(patch=sha(KIT/'llw7.patch'),header=sha(header),stage='R28A_FIX1',sdk=sdk_rev,bundle_id=meta['CFBundleIdentifier'],commit=PIN,tree=TREE,uuid=ids[0].upper(),sha256=sha(binary),plist_sha256=sha(plist),compiled_changes=changes)
    (out/'identity.json').write_text(json.dumps(proof,indent=2))
    note(json.dumps(proof))
    note('BUILD PASS. No installation. Runtime and LLW lifecycle review pending.')
if __name__=='__main__':
    out=Path(tempfile.mkdtemp(prefix='TRICKSTER-R28A_FIX1-',dir=Path.home()))
    log=out/'TRICKSTER_R28A_FIX1_BUILD.txt'
    print(log,flush=True)
    try:run(out,log)
    except Exception:
        with log.open('a') as f:traceback.print_exc(file=f)
        print('\n'.join(log.read_text(errors='replace').splitlines()[-12:]))
        sys.exit(1)
    finally:
        if sys.platform=='darwin' and log.exists():subprocess.run(['/usr/bin/open','-R',str(log)],check=False)
