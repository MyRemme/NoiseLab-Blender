# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild an editable NoiseLab extension from release data plus repository source."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,sys
root=Path(__file__).resolve().parents[1]
def digest(buf):return hashlib.sha256(buf).hexdigest()
def main(src,dest):
    checks={k:h for h,k in (line.split('  ',1) for line in (root/'SHA256SUMS.txt').read_text().splitlines())}
    assert digest(src.read_bytes())==checks['NoiseLab-4.0.2.zip'],'Unexpected release data'
    assert not dest.exists(),'Provide an unused output name'
    addon=root/'addon'
    local={p.relative_to(addon).as_posix():p for p in addon.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.blend1')}
    manifest='NoiseLab/QA/SHA256SUMS.txt'
    notices=('LICENSE','LICENSES/CC-BY-4.0.txt','ATTRIBUTION.md')
    with ZipFile(src) as original,ZipFile(dest,'x') as out:
        hashes={}
        assert set(local)<=set(original.namelist())
        for info in original.infolist():
            name=info.filename
            if name==manifest or name in notices:continue
            data=local[name].read_bytes() if name in local else original.read(info)
            if name.endswith('.py'):compile(data,name,'exec')
            if name.startswith('NoiseLab/'):hashes[name[9:]]=digest(data)
            out.writestr(name,data,compress_type=info.compress_type)
        for name in notices:
            out.writestr(name,(root/name).read_bytes(),compress_type=ZIP_DEFLATED)
        out.writestr(manifest,''.join(hashes[k]+'  '+k+'\n' for k in sorted(hashes)),compress_type=ZIP_DEFLATED)
    with ZipFile(dest) as out:assert out.testzip() is None
    print('Built',dest)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
