"""Migrate this task's new collectors and update references after the move to F:\\mame-src."""
from pathlib import Path
import json,re,shutil
OLD=Path('C:/Users/glauc/OneDrive/Documentos/claude/arcade/battle-of-midway/mame-src')
NEW=Path('F:/mame-src')
PATTERN=re.compile(rb'C:[\\/]+Users[\\/]+glauc[\\/]+OneDrive[\\/]+Documentos[\\/]+claude[\\/]+arcade[\\/]+battle-of-midway[\\/]+mame-src',re.I)
def run():
    copied=[]
    for rel in ('capture_scripts/console_refs','captures/referencias_consoles_01'):
        source=OLD/rel;dest=NEW/rel
        if source.exists()and not dest.exists():
            shutil.copytree(source,dest);copied.append(rel)
    targets=[]
    listing=NEW/'capture_scripts/caminhos_antigos_20261223.txt'
    if listing.exists():targets.extend(NEW/line.strip().replace('\\','/')for line in listing.read_text(encoding='utf-8-sig').splitlines()if line.strip())
    local=OLD.parent/'sega_graphics_work';installed=Path('E:/Users/glauc/Emulador/SEGADEV/1943hybrid/graficos')
    for root in(local,installed):
        targets.extend(root/rel for rel in ('tools/arcade_evidence.py','docs/scene_catalog.json','docs/TIROS_E_LIMITES.md','docs/superpowers/plans/2026-11-15-bg-and-framebuffer-options.md'))
    # Generated run configs and prose in the freshly transferred collection also follow the new root.
    for root in(NEW/'capture_scripts/console_refs',NEW/'captures/referencias_consoles_01'):
        targets.extend(p for p in root.rglob('*')if p.suffix.lower()in('.py','.lua','.md','.json','.txt','.cmd','.ps1','.mjs'))
    changed=[]
    for path in dict.fromkeys(targets):
        if not path.is_file():continue
        before=path.read_bytes();after,count=PATTERN.subn(b'F:/mame-src',before)
        if count:path.write_bytes(after);changed.append(dict(path=str(path),references=count))
    report=dict(old_root=str(OLD),new_root=str(NEW),copied=copied,updated=changed)
    (NEW/'capture_scripts/migracao_20261223.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':run()
