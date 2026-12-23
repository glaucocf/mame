"""Validate the short streams and write an offline delivery index; no emulation."""
import html
import json
import struct
import wave
import zlib
from pce_inventario_final import BASE, SOURCE, DEST, section


def state_records(path):
    decoder = zlib.decompressobj()
    pending = b''
    with path.open('rb') as f:
        while chunk := f.read(4096):
            pending += decoder.decompress(chunk)
            at = 0
            while len(pending) - at >= 8:
                frame, size = struct.unpack_from('<II', pending, at)
                if not 1 <= size <= 16 * 1024 * 1024:
                    raise ValueError('Invalid serialized state length')
                if len(pending) - at < size + 8:
                    break
                yield frame, pending[at + 8:at + 8 + size]
                at += 8 + size
            pending = pending[at:]
    if pending or not decoder.eof:
        raise ValueError(f'Truncated compressed stream: {path}')


def main():
    clips = []
    for folder in sorted((DEST / 'trechos').iterdir()):
        manifest = json.loads((folder / 'run.json').read_text())
        assert manifest['status'] == 'complete', folder
        last = 0
        for frame, state in state_records(folder / 'estados.zlib'):
            assert frame == last + 1, (folder, frame, last)
            assert len(section(state, 'BaseRAM')) == 8192
            assert len(section(state, 'SAT')) == 512
            assert len(section(state, 'VRAM')) == 65536
            assert len(section(state, 'color_table')) == 1024
            if frame == 1 or frame == manifest['captured_frames']:
                assert (folder / f'f{frame:06d}.state').read_bytes() == state
            last = frame
        assert last == manifest['captured_frames'] == 900
        with wave.open(str(folder / 'referencia_audio.wav'), 'rb') as wav:
            assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (2, 2, 44100)
            assert wav.getnframes() == manifest['audio_sample_frames']
            assert abs(wav.getnframes() / 44100 - last / manifest['fps']) < 1 / manifest['fps']
            duration = wav.getnframes() / 44100
        clips.append(dict(name=folder.name, frames=last, seconds=duration,
                          phase_start=manifest['phase_start'], phase_end=manifest['phase_end']))
        print(f'Validated {folder.name}: {last} consecutive states + stereo audio.', flush=True)
    catalogs = [json.loads((DEST / f'fase_{stage:02d}/coleta_01/catalogo.json').read_text())
                for stage in range(7, 13)]
    metrics = [json.loads(p.read_text()) for p in sorted((DEST / 'execucoes').glob('*.json'))]
    report = dict(existing_states_extracted=sum(c['states'] for c in catalogs),
                  emulated_frames=sum(c['frames'] for c in clips), clips=clips, catalogs=catalogs,
                  successful_limited_runs=sum(m['exit_code'] == 0 for m in metrics),
                  configured_cpu_cap_total_percent=2.08,
                  validation='continuous frame numbering; full BaseRAM/SAT/VRAM/color_table lengths; first/last state identity; stereo PCM length within one emulated frame')
    (DEST / 'validacao.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    summary = json.loads((DEST / 'comparacao_totaku/resultado.json').read_text())
    titles = {7: 'TOTAKU original', 8: 'SUIJO YOSAI', 9: 'AYAKO KAI',
              10: 'SENTO RESSHA', 11: 'TOTAKU KAI — aproximação', 12: 'TOTAKU KAI — combate final'}
    parts = ['<!doctype html><html lang="pt-BR"><meta charset="utf-8">',
             '<title>1943 Kai PCE — recursos inéditos</title>',
             '<style>body{background:#171b23;color:#eee;font:17px/1.6 system-ui;max-width:1200px;margin:32px auto;padding:0 24px}a{color:#8bcaff}img{max-width:100%;image-rendering:pixelated}section{border-top:1px solid #555;padding:24px 0}.native{width:256px;margin:8px}audio{display:block;width:500px;max-width:100%}table{border-collapse:collapse}td,th{padding:8px;border:1px solid #555}small{color:#bfc6d3}</style>',
             '<h1>1943 Kai — PC Engine</h1>',
             '<p>Recursos das quatro missões inéditas, E75 com upgrade e comparação inicial dos navios finais. '
             'Extração a partir de 366 estados existentes; seis novos trechos de 900 quadros. '
             'Os trechos guardam o estado completo de cada quadro e áudio estéreo.</p>',
             '<p>Coleta sequencial, prioridade baixa, um núcleo lógico e limite de CPU configurado em 2,08% do total deste notebook. '
             'Não há monitoramento de temperatura. Os limites e o consumo medido estão em <a href="execucoes/">execucoes</a>.</p>',
             '<p><a href="LEIA-ME.md">Como usar e limites</a> · <a href="validacao.json">Validação</a></p>',
             '<h2>E75 antes e depois do upgrade</h2><img src="comparacao_totaku/e75_antes_depois.png" alt="E75 original e com jatos em seis amostras">',
             '<h2>TOTAKU e TOTAKU KAI</h2>',
             '<p>Nas duas amostras, os 704 tiles da faixa de casco examinada reutilizam exatamente os mesmos dados de desenho, '
             'após alinhar a BAT em 16 linhas de tiles. Isso não prova igualdade de ataques, HP ou colisão. '
             'Há diferenças de cores na região comparada, que inclui água.</p>',
             '<img src="comparacao_totaku/bg_alinhado.png" alt="Mapas dos dois navios alinhados">',
             '<p><a href="comparacao_totaku/resultado.json">Medição</a> · <a href="comparacao_totaku/totaku_lado_a_lado.png">Telas nativas</a></p>']
    for cat in catalogs:
        stage = cat['stage_requested']
        relative = f'fase_{stage:02d}/coleta_01'
        frame = {7: 18000, 8: 18000, 9: 6000, 10: 6000, 11: 12000, 12: 6000}[stage]
        native = f'../referencias_consoles_01/pce/fase_{stage:02d}/coleta_01/f{frame:06d}.png'
        parts.extend([f'<section><h2>Índice {stage}: {html.escape(titles[stage])}</h2>',
                      f'<img class="native" src="{native}" alt="Captura nativa">',
                      f'<p>{cat["states"]} estados; {cat["bg_patterns"]} padrões BG 8×8; '
                      f'{cat["sprite_patterns"]} padrões de sprite 16×16. Contagens por execução, incluindo menus e transições; '
                      'não são contagens globais de peças inéditas.</p>',
                      f'<p><a href="{relative}/catalogo.json">Resumo</a> · '
                      f'<a href="{relative}/quadros.csv">Índice de quadros/fase nativa</a> · '
                      f'<a href="{relative}/f{frame:06d}.bg.png">Mapa BG completo</a> · '
                      f'<a href="{relative}/f{frame:06d}.sprites.png">Plano de sprites</a></p>'])
        for name in ('bg', 'sprites'):
            links = ' · '.join(f'<a href="{relative}/{p.name}">{name} página {i + 1}</a>'
                               for i, p in enumerate(sorted((DEST / relative).glob(f'{name}_atlas_*.png'))))
            parts.append(f'<p>{links}</p>')
        for clip in clips:
            if clip['phase_start'] == stage:
                path = f'trechos/{clip["name"]}'
                parts.append(f'<p>{html.escape(clip["name"])} — {clip["frames"]} quadros / '
                             f'{clip["seconds"]:.2f}s. Áudio do jogo com efeitos, sem isolamento musical.</p>'
                             f'<audio controls preload="none" src="{path}/referencia_audio.wav"></audio>'
                             f'<p><a href="{path}/run.json">Parâmetros e origem</a> · '
                             f'<a href="{path}/eventos.csv">Assistências e eventos</a></p>')
        parts.append('</section>')
    parts.append('</html>')
    (DEST / 'index.html').write_text('\n'.join(parts), encoding='utf-8')
    rows = '\n'.join(f'| {c["stage_requested"]} | {titles[c["stage_requested"]]} | {c["states"]} | '
                     f'{c["bg_patterns"]} | {c["sprite_patterns"]} |' for c in catalogs)
    readme = f'''# PCE — recursos inéditos e comparação dos navios

Abra **index.html** nesta pasta para ver as imagens, mapas e ouvir os seis trechos.
Raiz: `F:\\mame-src\\captures\\pce_ineditas_01`.

## Entrega desta retomada

| Índice interno | Conteúdo | Estados antigos extraídos | BG 8×8 | Sprite 16×16 |
|---:|---|---:|---:|---:|
{rows}

São 366 estados existentes extraídos, preservando os originais. As contagens são por execução, com repetições entre fases, menus e transições. Os 61 estados de cada execução não representam todas as animações: normalmente estão separados por 300 quadros. Consulte `quadros.csv` e o campo `phase` em cada JSON para separar a fase pedida da fase efetivamente exibida. A seleção foi direta, não uma campanha contínua.

Os cartões de alvo mostram SUIJO YOSAI no índice 8, AYAKO KAI no 9, SENTO RESSHA no 10 e TOTAKU KAI no 11. O combate final ocupa o índice 12; a execução já existente `fase_11/invenc_mega_k12_01/eventos.csv` registra a transição nativa 11→12 no quadro 19770. TOTAKU original foi identificada pelo cartão do índice 7. Isso explica os cinco índices usados para as quatro missões inéditas; não confundir índice interno com missão nomeada.

## Arquivos gráficos

Em cada `fase_NN/coleta_01`:

- `bg_indices.bin`: 64 bytes por padrão 8×8, um índice 0–15 por pixel; ordem do `id` em `bg_padroes.json`.
- `sprites_indices.bin`: 256 bytes por padrão 16×16, um índice por pixel; ordem de `sprites_padroes.json`.
- `*_planar.bin`: bytes nativos concatenados, 32 por tile BG ou 128 por padrão sprite.
- `*_paletas.json`: variantes de cor; cada uma conserva o padrão, os 16 valores VCE e números de paleta observados. Não foram fundidas entradas iguais nem convertidas para Sega.
- `*_atlas_XX.png`: folhas numeradas; os números apontam para as variantes em `*_paletas.json`.
- `fNNNNNN.json`: referência e SHA-256 do estado de origem; fase nativa, arma/nível, registradores, BAT e SAT com slots, coordenadas, atributos, paletas e peças.
- `fNNNNNN.bat.bin`, `.sat.bin`, `.pal.bin`: tabelas brutas de cada amostra. `.bg.png` mostra a BAT inteira; `.sprites.png` mostra as peças na área de coordenadas do VDC.

As reconstruções não aplicam todos os efeitos de raster, recorte do core ou mistura de prioridade do hardware. A imagem nativa continua na coleta original e aparece no índice HTML. Uma entrada SAT é uma peça gráfica, não necessariamente um inimigo/canhão lógico. Sprites extraídos abrangem a área 512×512 considerada pelo extrator; entradas fora dela permanecem descritas na SAT bruta/JSON.

## Novos trechos e áudio

Seis diretórios em `trechos`: fortaleza, AYAKO KAI, trem, aproximação da TOTAKU KAI, combate da TOTAKU KAI e combate da TOTAKU original. Cada um registra **900 quadros consecutivos**, total de **5400 quadros novos**, sem frameskip. O áudio tem aproximadamente 15,04 segundos, estéreo PCM 16 bits/44,1 kHz.

`estados.zlib` contém todos os quadros, não apenas as imagens de amostra: registros uint32 quadro local + uint32 tamanho + estado serializado completo, little endian. PNG/`.state` a cada 60 quadros, além do primeiro e último. Os quadros locais reiniciam em 1; o estado inicial e seu hash ficam em `run.json`. `eventos.csv` registra o resgate condicional de energia positiva abaixo de 24 para 64. Nenhuma arma ou HP inimigo foi forçado nestes trechos e nenhum botão foi pressionado. As assistências herdadas da coleta original devem ser consideradas.

**WAV é referência do áudio misturado do jogo, com efeitos. Não é faixa musical isolada nem loop completo.** O estado completo de cada quadro preserva também o material do PSG para pesquisa posterior. Identificar e isolar as músicas exclusivas continua pendente.

`validacao.json` confirma numeração contínua, quantidade de estados, seções RAM/SAT/VRAM/paleta, identidade dos estados inicial/final gravados e duração PCM compatível com os quadros em margem inferior a um quadro. Isso valida o registro, não conclui a lógica do jogo.

## Comparação TOTAKU × TOTAKU KAI

Veja `comparacao_totaku/`. Os estados examinados foram índice 7/quadro 18000 e índice 12/quadro 6000. Após alinhamento cíclico de 16 linhas da BAT, **704/704 tiles das colunas 11–21 possuem os mesmos bytes de desenho**. A faixa inclui casco e água. Cores efetivamente desenhadas coincidem em 459/704 tiles; diferenças de paleta/água não significam casco redesenhado. O painel alinhado permite conferir a reutilização visual.

Isso **não prova igualdade de armamento, HP, colisão, scripts ou condição de vitória**. A matriz de partes atingíveis e padrões de ataque ainda precisa ser fechada por testes controlados, mantendo separados avião antigo e avião com upgrade. Não deduzir HP de meros bytes decrescentes.

`e75_antes_depois.png` mostra seis amostras de cada avião. Cada imagem foi montada somente com as células do slot SAT observado do jogador, sem projéteis/inimigos sobrepostos do plano completo. Os JSONs conservam a origem, padrões e paletas.

## Limite de carga e continuação

Toda execução nova deve passar por `capture_scripts/console_refs/tarefa_limitada.py`: um único trabalhador, afinidade em um núcleo lógico, prioridade ociosa, Job Object com limite de CPU, bloqueio de segunda tarefa e encerramento automático. Neste notebook de 12 processadores lógicos, o teto nominal é 2,08% do total, aproximadamente 25% de um núcleo. Os registros em `execucoes` guardam parâmetros, uso de CPU, duração e resultado. O controle é de escalonamento; não mede nem garante temperatura. Não iniciar lotes antigos paralelos ou execuções sem limite.

Exemplo de continuação curta, usando nome **novo**:

```powershell
Set-Location F:\\mame-src
python capture_scripts/console_refs/tarefa_limitada.py --seconds 120 capture_scripts/console_refs/pce_trecho_curto.py --state captures/referencias_consoles_01/pce/fase_12/coleta_01/f006000.state --name totaku_kai_tiro_02 --frames 900 --fire
```

Primeiro fechar a comparação de armamento e resistência dos dois navios; completar animações/tiros do E75 com upgrade e músicas exclusivas. A campanha completa está autorizada pelo usuário se necessária, mas não é preciso repetir fases já cobertas para destravar a fortaleza. NES fica em segundo plano nesta retomada. Não apagar os ensaios anteriores.
'''
    (DEST / 'LEIA-ME.md').write_text(readme, encoding='utf-8')
    print(f'Wrote {DEST / "index.html"}; 366 existing states and 5400 new frames.', flush=True)


if __name__ == '__main__':
    main()
