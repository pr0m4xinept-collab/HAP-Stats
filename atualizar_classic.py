"""HAP Classic: independent history and public charts; PT119 remains unchanged."""
from atualizar import *
import sys

CONFIG = dict(world='ptc1', tribe_name='Hunters Anti Pest', tribe_tag='-HAP-', leader='pr0m4xine111', history_days=90)
HISTORY = ROOT/'data'/'history-classic.json'
OUTPUT = ROOT/'public'/'classic'

def top_three(hist,out,demo=False):
    """Compare real observations; daily provisional results are explicitly labelled."""
    s=hist[-1]; now=datetime.fromisoformat(s['time'])
    players=s.get('players')
    for days in (1,7):
        target=now-timedelta(days=days)
        old=[z for z in hist if z.get('players') is not None and
             target-timedelta(hours=3)<=datetime.fromisoformat(z['time'])<=target]
        ranked=[]
        partial=False
        if not old and days==1 and players is not None:
            ids={p[0] for p in players}
            candidates=[z for z in hist[:-1] if z.get('players') is not None and
                        target<datetime.fromisoformat(z['time'])<now and
                        any(p[0] in ids for p in z['players'])]
            if candidates:
                old=[candidates[0]]
                partial=True
        if old and players is not None:
            base=old[-1]; prev={p[0]:p[2] for p in base['players']}
            ranked=sorted([(p[2]-prev[p[0]],p[0],p[1]) for p in players if p[0] in prev],
                          key=lambda p:(-p[0],p[1]))[:3]
        f=plt.figure(figsize=(6.2,3.0),dpi=120,facecolor=BG)
        title='EVOLUÇÃO PARCIAL' if partial else ('24 HORAS' if days==1 else '7 DIAS')
        f.text(.045,.94,'HAP | TOP 3 — '+title,
               va='top',weight='bold',fontsize=12,color=RED)
        detail='Variação de pontos públicos · '+s['world'].upper()
        if ranked:
            minutes=int((now-datetime.fromisoformat(base['time'])).total_seconds()//60)
            detail+=f' · Período real: {minutes//60}h{minutes%60:02d}'
        f.text(.045,.83,detail,fontsize=8,color=MUTED)
        a=f.add_axes([.12,.36,.84,.36],facecolor=PANEL)
        if ranked:
            for i,(gain,pid,name) in enumerate(ranked):
                ts=[]; vs=[]
                for z in hist:
                    if datetime.fromisoformat(z['time'])<datetime.fromisoformat(base['time']): continue
                    p=next((p for p in (z.get('players') or []) if p[0]==pid),None)
                    ts.append(local(z['time'])); vs.append(p[2]-prev[pid] if p is not None else float('nan'))
                a.plot(ts,vs,lw=2,marker='o' if len(ts)<=12 else None,markersize=3,
                       color=[GOLD,BLUE,RED][i],label=f'{i+1}. {name[:25]} ({gain:+,} pts)')
            a.legend(loc='upper left',bbox_to_anchor=(0,-.28),ncol=1,fontsize=7,frameon=False)
            a.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=2,maxticks=4,tz=TZ))
            a.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M' if days==1 else '%d/%m',tz=TZ))
            a.yaxis.set_major_locator(MaxNLocator(integer=True,nbins=4))
            a.grid(axis='y',alpha=.25);a.tick_params(labelsize=7)
            f.subplots_adjust(bottom=.25)
        else:
            a.axis('off');a.text(.5,.5,('A aguardar segunda recolha comparável' if days==1 else 'A aguardar histórico comparável de 7 dias'),
                                 ha='center',va='center',transform=a.transAxes,color=MUTED,fontsize=10)
        f.text(.965,.025,('DEMONSTRAÇÃO · ' if demo else '')+'Consulta: '+local(s['time']).strftime('%d/%m/%Y %H:%M %Z'),
               ha='right',fontsize=7,color=MUTED)
        save(f,out,'top3-24h.png' if days==1 else 'top3-7d.png')


def identify(cfg, history, loader=fetch):
    tribes = parse_tribes(loader(cfg['world'], 'ally'))
    matches = [t for t in tribes if t['tag'].strip().casefold() == cfg['tribe_tag'].casefold()]
    if len(matches) != 1:
        raise ValueError('Tag HAP não identificada de forma única no Classic')
    tribe = matches[0]
    if history:
        if any(z['world'] != cfg['world'] or z['id'] != tribe['id'] for z in history):
            raise ValueError('Histórico Classic incompatível com a tribo atual')
    else:
        leaders = [r for r in loader(cfg['world'], 'player') if len(r)==6 and norm(unquote_plus(r[1]))==norm(cfg['leader'])]
        if len(leaders)!=1 or num(leaders[0][2])!=tribe['id']:
            raise ValueError('Líder e tag HAP não coincidem no Classic; confirmar configuração')
    return tribe['id']

def render_classic(history, out=OUTPUT):
    render(history, out)
    top_three(history, out)
    index = out/'index.html'
    page = index.read_text(encoding='utf-8')
    marker = '<p>Outros períodos:'
    if marker not in page:
        raise ValueError('Modelo HTML incompatível')
    page = page.replace(marker, '<h2>TOP 3 — evolução individual</h2><img src="top3-24h.png" alt="TOP 3 diário"><img src="top3-7d.png" alt="TOP 3 semanal"><p>Variação de pontos em períodos comparáveis. Antes de 24 horas, a evolução diária é parcial e identificada no gráfico. Não mede tropas privadas, atividade online ou farm.</p>'+marker, 1)
    page = page.replace("['resumo.png','evolucao.png','militar.png']", "['hap-economia.png','hap-militar.png','top3-24h.png','top3-7d.png']")
    index.write_text(page, encoding='utf-8')

def run():
    cfg = CONFIG.copy()
    history = json.loads(HISTORY.read_text(encoding='utf-8')) if HISTORY.exists() else []
    if any(z['world'] != cfg['world'] for z in history):
        raise ValueError('Histórico Classic pertence a outro mundo')
    try:
        cfg['tribe_id'] = identify(cfg, history)
        snapshot = collect(cfg, history)
    except Exception as exc:
        if history:
            render_classic(history)
        print(f'::error::Classic: {exc}', file=sys.stderr)
        raise
    history = append_history(history, snapshot, cfg['history_days'])
    render_classic(history)
    HISTORY.parent.mkdir(exist_ok=True)
    tmp = HISTORY.with_suffix('.tmp')
    tmp.write_text(json.dumps(history, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')
    tmp.replace(HISTORY)
    print('Classic atualizado:', snapshot['name'], snapshot['id'], snapshot['time'])

if __name__ == '__main__':
    run()
