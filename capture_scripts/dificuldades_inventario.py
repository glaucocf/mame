"""Read the local executable's DIP definitions; no game campaign is run."""
from pathlib import Path
import json,subprocess,xml.etree.ElementTree as ET
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'captures/dificuldades_01'
OUT.mkdir(parents=True,exist_ok=True)
result=[]
for rom in ('1943h10000','1943h11111'):
    xml=subprocess.check_output([str(BASE/'1943h.exe'),rom,'-listxml'],cwd=BASE)
    (OUT/f'{rom}_driver.xml').write_bytes(xml)
    root=ET.fromstring(xml);machine=next(m for m in root.findall('machine') if m.get('name')==rom)
    fields=[]
    for switch in machine.findall('dipswitch'):
        if switch.get('name') in ('Difficulty','Starting Stage','2 Player Game'):
            fields.append(dict(switch.attrib,values=[v.attrib for v in switch.findall('dipvalue')]))
    result.append(dict(rom=rom,description=machine.findtext('description'),fields=fields))
(OUT/'inventario.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2),flush=True)
