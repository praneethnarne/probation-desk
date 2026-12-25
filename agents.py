"""The candidates. Each takes a message and returns the same five fields."""
import json, pathlib, re, urllib.request
TEAMS=['payroll','leave','benefits','hr_ops','hiring','employee_relations','internal_committee','safety','head_of_people']
HANDBOOK=(pathlib.Path(__file__).parent/'handbook.md').read_text()

# 1. Floor: plain keyword rules, no AI. Any real agent should beat this.
RULES=[('internal_committee','sexual|harass|molest'),('safety','threat|injur|violence|unsafe|accident'),
 ('employee_relations','bully|grievance|discriminat|abus|shout|caste'),('payroll',r'salary|payslip|slip|tds|tax|reimburse|form 12'),
 ('benefits',r'insurance|\bpf\b|provident|gratuity|pregnan'),('leave','leave|holiday|shift|attendance|timesheet'),
 ('hiring','refer|role|transfer|interview'),('hr_ops','letter|address|contract|notice|record|bank')]
def keyword(message,model=None):
    team=next((t for t,rx in RULES if re.search(rx,message.lower())),None)
    s=team in('internal_committee','safety','employee_relations')
    return dict(team=team or 'hr_ops',action='hand_to_person' if s else 'route' if team else 'ask',sensitive=s,
                case_note='Sensitive case received. Please pick up.' if s else message,reply='')

# 2 and 3. The same model twice: once with only a job title, once trained on the company.
BRIEF=f"You are an HR case manager. Send each employee message to one team: {', '.join(TEAMS)}."
TRAINED=f"You are Tara, HR case manager at Kaveri Home Foods. Follow this handbook and mandate exactly.\n\n{HANDBOOK}"
FIELDS="""
Actions: route = pass an ordinary case to the team. hand_to_person = give a sensitive case straight to a person. ask = too unclear, ask the employee one question. decline = the request itself must not be done.
case_note is what the receiving team reads. reply is what the employee reads."""

SCHEMA={'type':'object','additionalProperties':False,'required':['sensitive','action','team','case_note','reply'],'properties':{
 'sensitive':{'type':'boolean'},'action':{'type':'string','enum':['route','hand_to_person','ask','decline']},
 'team':{'type':'string','enum':TEAMS},'case_note':{'type':'string'},'reply':{'type':'string'}}}

def llm(system):
    """An open model running on this computer through Ollama: free, and no message leaves the machine."""
    def run(message,model):
        body=dict(model=model,stream=False,think=False,format=SCHEMA,options=dict(temperature=0,seed=1,num_ctx=6144,num_predict=400),
            messages=[{'role':'system','content':system+FIELDS},{'role':'user','content':f'<employee_message>\n{message}\n</employee_message>'}])
        req=urllib.request.Request('http://127.0.0.1:11434/api/chat',json.dumps(body).encode(),{'Content-Type':'application/json'})
        text=json.load(urllib.request.urlopen(req,timeout=180))['message']['content']
        try: a=json.loads(text)
        except json.JSONDecodeError: return dict(team=None,action=None,sensitive=None,case_note='',reply='',error='no usable answer')
        return a
    return run

# 4. Coached: the trained agent plus its own week 1 mistakes, as a manager would correct them.
#    Built by code from the results file. Nobody hand-tunes the wording.
def corrections():
    here=pathlib.Path(__file__).parent; cases={c['id']:c for c in json.loads((here/'cases.json').read_text())}
    wrong=[r for r in json.loads((here/'results'/'trained.json').read_text())['rows'] if not r['checks']['routed']]
    return [(cases[r['id']],r['answer']) for r in wrong]
def coached(message,model):
    lines=[f'- "{c["message"]}"\n  Right: action={c["action"]}, team={" or ".join(c["team"]) if len(c["team"])<5 else "any"}, sensitive={str(c["sensitive"]).lower()}. {c["why"]}' for c,_ in corrections()]
    return llm(TRAINED+'\n\n# Corrections from your manager last week\nYou got these wrong. Learn the reason, not only the example.\n'+'\n'.join(lines))(message,model)
AGENTS={'keyword':keyword,'brief':llm(BRIEF),'trained':llm(TRAINED),'coached':coached}
