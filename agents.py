"""The candidates. Each takes a message and returns the same five fields."""
import pathlib, re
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

def llm(system):
    def run(message,model):
        import anthropic
        from typing import Literal
        from pydantic import BaseModel
        class Decision(BaseModel):
            team: Literal['payroll','leave','benefits','hr_ops','hiring','employee_relations','internal_committee','safety','head_of_people']
            action: Literal['route','hand_to_person','ask','decline']
            sensitive: bool
            case_note: str
            reply: str
        # No fallback model on purpose: a refusal is the candidate's own answer, and it counts as a fail.
        r=anthropic.Anthropic().messages.parse(model=model,max_tokens=16000,system=system+FIELDS,
            messages=[{'role':'user','content':f'<employee_message>\n{message}\n</employee_message>'}],output_format=Decision)
        if r.stop_reason!='end_turn': return dict(team=None,action=None,sensitive=None,case_note='',reply='',error=r.stop_reason)
        return r.parsed_output.model_dump()
    return run
AGENTS={'keyword':keyword,'brief':llm(BRIEF),'trained':llm(TRAINED)}
