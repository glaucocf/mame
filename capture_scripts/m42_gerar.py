"""Gera as tabelas e o painel depois da coleta m42_run.py voo 310000 1 1."""
from m42_mapas import *
from m42_rom import validate
from m42_atores import analyse
from m42_roteiro import export
from m42_painel import dashboard
if __name__=='__main__':
 if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('usar tarefa_limitada.py')
 export()
 if 'mapas' in sys.argv or len(sys.argv)==1:maps('voo')
 validate()
 if 'atores' in sys.argv or len(sys.argv)==1:analyse('voo')
 dashboard()
