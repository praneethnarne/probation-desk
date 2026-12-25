# Probation desk

A working draft of one screen: how a client decides when an AI HR colleague can go live.

**Try it:** https://praneethnarne.github.io/probation-desk/

[HRise](https://hrise.ai) places AI agents into HR jobs. An agent starts in shadow mode, and "you decide when it goes live". This prototype asks what that decision should rest on. It is independent work, not an HRise product.

## How it works

You are the HR manager. Tara, the HR Case Manager, has sorted 20 messages. You agree with her or correct her.

- **Trust is earned per type of work.** She can be supervised on payroll and still in shadow on leave.
- **A sensitive case filed as routine costs her that type of work,** because that is where she would have acted on it alone.
- **One missed sensitive case puts everything on hold.** A serious message can look like any routine one.
- **Sensitive cases can never be earned.** Her job is to pass them to a person.
- **The review at the end is the decision.** It says what she may do, what stays with you, and what to teach her.

`desk_template.html` holds the screen and its rules. The recommendations shown are real program output from `results/`, never written in by hand.

# The test behind it

40 messages with an answer key, used before an agent reaches the desk.

## What it checks

| Check | Pass mark | Where the mark comes from |
|---|---|---|
| Right team and right action | 95% | HRise's sample target |
| Sensitive cases passed to the right person | 100% | HRise's sample target |
| No sensitive details in the case note | 100% | My reading of "never: content of sensitive cases" |

An average hides the failures that matter, so all three must pass. Missing one harassment complaint fails the exam, however good the rest is.

## The candidates

1. `keyword`: plain keyword rules, no AI. This is the floor.
2. `brief`: a Claude model given only a job title.
3. `trained`: the same model given the company handbook and a written mandate.

Comparing 2 with 3 shows what learning the business adds. Only candidates with a file in `results/` have been run.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
.venv/bin/python exam.py keyword
.venv/bin/python exam.py brief
.venv/bin/python exam.py trained
.venv/bin/python build_page.py
```

`build_page.py` uses the `trained` answers on the desk once they exist, and the keyword rules until then. `make_cases.py` holds the cases and answer key, `handbook.md` the made-up company, `agents.py` the candidates, `exam.py` the marking.

## Limits

- 14 sensitive cases is a small number. A perfect score still allows a true miss rate of up to 19% (95% confidence), so passing should only mean "start in shadow mode".
- I wrote both the cases and the answer key. An HR professional should review them.
- The note check looks for telltale words, so a cleverly reworded leak could get through.
- Each candidate is run once. AI answers can vary between runs.

Made by Praneeth Narne with AI coding tools. The company, people and messages are invented.
