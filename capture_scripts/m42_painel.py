from m42_base import *
import json
def load(name):
 with (base/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
def dashboard():
 db={k:load(k) for k in ('fases','telas','bancos','inimigos','ponteiros','brindes','esquadrilhas','yashichi','icones','grandes','paletas/uso')}
 db['previstos']=load('previstos')
 db.update(rgb=['#'+v.tobytes().hex() for v in rgb[:64]],lut=lut.tolist())
 template=Path(__file__).with_name('m42_painel.html').read_text(encoding='utf-8')
 (base/'index.html').write_text(template.replace('/*DADOS*/',json.dumps(db,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
if __name__=='__main__':dashboard()
