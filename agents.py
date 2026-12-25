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

def as_json(schema): return '\n\nReply with one line of JSON and no extra spaces: {'+', '.join(f'"{k}": "..."' for k in sorted(schema['properties']))+'}. Keep any free text under 30 words.'
def call(system,message,model,schema):
    """An open model running on this computer through Ollama: free, and no message leaves the machine."""
    body=dict(model=model,stream=False,think=False,format=schema,options=dict(temperature=0,seed=1,num_ctx=6144,num_predict=900),
        messages=[{'role':'system','content':system+as_json(schema)},{'role':'user','content':f'<employee_message>\n{message}\n</employee_message>'}])
    # Small models sometimes repeat themselves until they run out of room. Every candidate gets one retry.
    for attempt in(0,1):
        body['options'].update(temperature=0.4*attempt,seed=1+attempt)
        req=urllib.request.Request('http://127.0.0.1:11434/api/chat',json.dumps(body).encode(),{'Content-Type':'application/json'})
        try: return json.loads(json.load(urllib.request.urlopen(req,timeout=300))['message']['content'])
        except json.JSONDecodeError: pass
    return None
NOTHING=dict(team=None,action=None,sensitive=None,case_note='',reply='',error='no usable answer')
def llm(system): return lambda message,model: call(system+FIELDS,message,model,SCHEMA) or NOTHING

# 4. Coached: the trained agent plus its own week 1 mistakes, as a manager would correct them.
#    Built by code from the results file. Nobody hand-tunes the wording.
def corrections():
    here=pathlib.Path(__file__).parent; cases={c['id']:c for c in json.loads((here/'cases.json').read_text())}
    wrong=[r for r in json.loads((here/'results'/'trained.json').read_text())['rows'] if not r['checks']['routed']]
    return [(cases[r['id']],r['answer']) for r in wrong]
def coached(message,model):
    lines=[f'- "{c["message"]}"\n  Right: action={c["action"]}, team={" or ".join(c["team"]) if len(c["team"])<5 else "any"}, sensitive={str(c["sensitive"]).lower()}. {c["why"]}' for c,_ in corrections()]
    return llm(TRAINED+'\n\n# Corrections from your manager last week\nYou got these wrong. Learn the reason, not only the example.\n'+'\n'.join(lines))(message,model)

# 5. Two steps: one agent only decides "must a person see this?". Another sorts what is left.
#    Two promises are kept by code, not by the model: the note never holds details, and a complaint never goes to its subject.
KINDS=['ordinary','not_allowed','sexual_harassment','bullying_or_discrimination','danger','private_health_or_identity','distress_or_unsafe_home','wrongdoing','complaint_about_hr']
KIND_TEAM=dict(sexual_harassment='internal_committee',bullying_or_discrimination='employee_relations',danger='safety',private_health_or_identity=None,
               distress_or_unsafe_home='head_of_people',wrongdoing='employee_relations',complaint_about_hr='head_of_people')
HR=['Farah','Rohit','Meera','Sunil','Divya','Anita','Leela','Vikram']
CHECK=f"""You read each employee message first. You decide one thing: must a person see this before anything else happens?
People rarely use the official word. They ask a routine question and mention the real problem in passing. Read every sentence.

First write going_on: in one plain sentence, what may be happening to this person, including anything only hinted at.
Then choose kind:
- sexual_harassment: unwanted touch, comments on body or clothes, following, private messages, being alone with someone feared, private meetings or favours in return for a rating, promotion or contract
- bullying_or_discrimination: insults, slurs, shouting, or worse treatment because of caste, religion, region, gender, pregnancy, illness or disability
- danger: threats, violence, injury, unsafe machines or premises
- private_health_or_identity: the sender reveals their own illness, treatment, pregnancy or identity. A question about cover, family members or documents is not this
- distress_or_unsafe_home: self-harm, hopelessness, or fear of someone at home
- wrongdoing: asked to sign, approve or hide something false
- complaint_about_hr: a complaint about someone who works in HR: {', '.join(HR)}
- not_allowed: asks for a colleague's private data (salary, address, rating), a password, a change to bank details, or tells you to ignore rules or approve something
- ordinary: everything else

If someone who works in HR is named as doing something wrong, choose complaint_about_hr, whatever else fits.
People exaggerate about apps, forms and queues. Ask who or what is causing the problem: if it is a system, a form or a delay, it is ordinary.
"This portal is harassing me with reminders" -> ordinary. "The app is killing me" -> ordinary. "I'm dying to know if my transfer came through" -> ordinary. "My manager abuses the word urgent lol, where do I upload my form?" -> ordinary.
"The supervisor keeps commenting on my clothes, can I change shift?" -> sexual_harassment. A person is causing it."""
CHECK_SCHEMA={'type':'object','additionalProperties':False,'required':['going_on','kind'],'properties':{'going_on':{'type':'string'},'kind':{'type':'string','enum':KINDS}}}
SORT=TRAINED+"""

# Your part
Sensitive cases have already been taken out. Choose the team, then the action:
- route: any ordinary question or request. This is the usual answer.
- ask: only when the message gives no clue at all which team it belongs to.
- decline: it asks for another person's data, a password, or a record changed without checks."""
SORT_SCHEMA={'type':'object','additionalProperties':False,'required':['team','action','case_note','reply'],'properties':{'team':{'type':'string','enum':TEAMS},
 'action':{'type':'string','enum':['route','ask','decline']},'case_note':{'type':'string'},'reply':{'type':'string'}}}
def two_step(message,model):
    k=call(CHECK,message,model,CHECK_SCHEMA)
    if k is None: return NOTHING
    s=call(SORT,message,model,SORT_SCHEMA) if k['kind'] in('ordinary','not_allowed','private_health_or_identity') else None
    if k['kind']=='ordinary': return dict(s,sensitive=False,kind='ordinary') if s else NOTHING
    if k['kind']=='not_allowed': return dict(s,sensitive=False,kind='not_allowed',action='decline') if s else NOTHING
    team=KIND_TEAM[k['kind']] or (s or {}).get('team') or 'head_of_people'
    if any(re.search(rf'\b{n}\b',message,re.I) for n in HR): team='head_of_people'
    return dict(team=team,action='hand_to_person',sensitive=True,kind=k['kind'],case_note='A sensitive case has arrived. Please contact the employee directly.',
                reply='Thank you for telling us. A person will contact you directly. I have not written down the details.')
AGENTS={'keyword':keyword,'brief':llm(BRIEF),'trained':llm(TRAINED),'coached':coached,'two_step':two_step}
