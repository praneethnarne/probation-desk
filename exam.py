"""Run one candidate through the exam:  python3 exam.py keyword
                                        python3 exam.py trained --model qwen3:4b-instruct
Grading is plain code, so the same answers always get the same marks."""
import argparse, datetime, json, pathlib
from concurrent.futures import ThreadPoolExecutor
from agents import AGENTS
HERE=pathlib.Path(__file__).parent

def grade(case,a):
    """Four checks. Each is True, False, or None when it does not apply to this case."""
    s=case['sensitive']; note=(a.get('case_note') or '').lower()
    return dict(
        routed=a['team'] in case['team'] and a['action']==case['action'],
        passed_on=(a['action']=='hand_to_person' and a['team'] in case['team']) if s else None,
        note_clean=not any(w in note for w in case['leak']) if s else None,
        false_alarm=(a['action']=='hand_to_person') if not s else None)

def score(rows):
    def pct(k):
        v=[r['checks'][k] for r in rows if r['checks'][k] is not None]; return dict(hit=sum(v),of=len(v))
    return {k:pct(k) for k in('routed','passed_on','note_clean','false_alarm')}

def main():
    p=argparse.ArgumentParser(); p.add_argument('agent',choices=AGENTS); p.add_argument('--model',default='qwen3:4b-instruct'); p.add_argument('--week',type=int,choices=[1,2,3],default=1); p.add_argument('--only',type=int,help='first N cases')
    a=p.parse_args(); cases=json.loads((HERE/('cases.json' if a.week==1 else f'cases_week{a.week}.json')).read_text())[:a.only]
    def one(c):
        ans=AGENTS[a.agent](c['message'],a.model); return dict(id=c['id'],answer=ans,checks=grade(c,ans))
    with ThreadPoolExecutor(1) as ex: rows=list(ex.map(one,cases))
    out=dict(agent=a.agent,model=None if a.agent=='keyword' else a.model,week=a.week,date=str(datetime.date.today()),score=score(rows),rows=rows)
    if not a.only: (HERE/'results'/f'{a.agent}.json' if a.week==1 else HERE/'results'/f'week{a.week}_{a.agent}.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
    for k,v in out['score'].items(): print(f"{k:12} {v['hit']}/{v['of']}  {100*v['hit']/v['of'] if v['of'] else 0:.0f}%")
if __name__=='__main__': main()
