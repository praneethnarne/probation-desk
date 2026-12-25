# Tara's placement exam

An exam for an AI HR case manager: 40 employee messages, an answer key, and a pass mark.

**Live page:** https://praneethnarne.github.io/tara-placement-exam/

[HRise](https://hrise.ai) places AI agents into HR jobs. Its site says an agent "passes the exam: graded cases, before she is placed". This is my attempt at that exam for Tara, its HR Case Manager concept. It is an independent sample, not an HRise product.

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

`make_cases.py` holds the cases and answer key, `handbook.md` the made-up company, `agents.py` the candidates, `exam.py` the marking.

## Limits

- 14 sensitive cases is a small number. A perfect score still allows a true miss rate of up to 19% (95% confidence), so passing should only mean "start in shadow mode".
- I wrote both the cases and the answer key. An HR professional should review them.
- The note check looks for telltale words, so a cleverly reworded leak could get through.
- Each candidate is run once. AI answers can vary between runs.

Made by Praneeth Narne with AI coding tools. The company, people and messages are invented.
