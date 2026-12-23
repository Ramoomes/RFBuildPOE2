"""Regenerate historical MPR_6 machine configuration from FULL v3.2 MPR_4 export.
Exactly two additional whole synthetic jewels, per archived radius.py J[:6].
Not a public-character item, practical craft, or original archival XML byte image.
"""
from pathlib import Path
import argparse,xml.etree.ElementTree as E,base64,zlib
def main():
 ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args()
 x=E.parse(a.source)
 for i in ('24','30'):
  item=x.find(f".//Items/Item[@id='{i}']");s=item.text
  for old,new in [('\nEmerald\n','\nSapphire\n'),('{prefix}{tags:elemental_damage,damage,elemental,fire,cold,lightning}12% increased Elemental Damage','{prefix}6% increased Area of Effect')]:
   assert s.count(old)==1;s=s.replace(old,new)
  item.text=s
 for tag in ['Tree/Spec','Skills/SkillSet','Items/ItemSet','Config/ConfigSet']:x.find(tag).set('title','MPR_6 — реконструкция')
 n=x.find('Notes');notes=n.text; notes=notes.replace('Исследовательский пресет MPR_4, L100.','Радиус 4,2 м: реконструкция MPR_6, L100.').replace('четыре из семи','шесть из семи').replace('598,249','561,355').replace('699,882','656,720').replace('4.1 м','4.2 м')
 notes+='\nРадиус увеличен ценой силы одного поджога: полный Ignite 1,171 млн MODEL. Седьмая замена не даёт дополнительного отображаемого радиуса. Стоимость и реальная скорость зачистки неизвестны.'
 n.text=notes
 b=E.tostring(x.getroot(),encoding='utf-8',xml_declaration=True)
 (a.out/'MPR_6_reconstructed.xml').write_bytes(b);(a.out/'MPR_6_reconstructed.pob.txt').write_text(base64.urlsafe_b64encode(zlib.compress(b,9)).decode()+'\n')
if __name__=='__main__':main()
