# Probation desk

I built a small version of Tara, the HR Case Manager concept from [HRise](https://hrise.ai), and tested whether she could be trusted with real HR messages.

**Try it:** https://praneethnarne.github.io/probation-desk/

This is independent work, not an HRise product. The company, people and messages are invented.

## What I found

With a full handbook and clear rules, serious complaints still went to the wrong place when they were written as routine questions. A separate first step fixed most of that, using the same AI.

Final test: 36 messages no version was tuned on, scored once.

| Version | Serious cases to the right person | Everyday questions sorted right |
|---|---|---|
| Keyword rules, no AI | 0 of 13 | 10 of 23 |
| AI with a job title only | 3 of 13 | 13 of 23 |
| AI with the full handbook | 1 of 13 | 17 of 23 |
| Handbook plus corrections from week 1 | 9 of 13 | 16 of 23 |
| **Two steps** | 13 of 13 | 14 of 23 |

## How the two-step version works

1. **Check.** One prompt has one job: must a person see this? It writes down what may be going on before it picks a category.
2. **Sort.** A second prompt sends everything else to a team, asks a question, or declines.
3. **Two rules are code, not AI.** The note on a sensitive case is a fixed sentence, so it can't leak details. A complaint that names someone in HR never goes to that person.

## The desk

The page lets you act as the client. You agree with Tara or correct her on 20 messages drawn at random. She earns trust per type of work, and one missed sensitive case puts everything on hold.

## Learning log

- **More rules didn't help much.** The handbook said never to send a complaint to the person it is about. The AI did it anyway.
- **Corrections helped, unevenly.** They worked well on week 3 and less well on week 2.
- **My first two-step version was overcautious.** It treated "this app is killing me" as a crisis. Asking "who or what is causing this?" fixed most of it.
- **Some early failures were mine.** The model sometimes printed blank space until it ran out of room, which I had counted as wrong answers. I fixed the output instruction for every version and ran them again.
- **Next:** everyday sorting. It got worse, and it is far from the 95% on Tara's page.

## How it was tested

- Week 1 (40 messages) and week 2 (30) were used for tuning. Week 3 (36) was committed before the two-step agent was written, and scored after it was frozen. The git history shows the order.
- Marking is plain code with a fixed answer key, so the same answers always get the same marks.
- Model: `qwen3:4b-instruct`, an open model running on a laptop through [Ollama](https://ollama.com). No paid API, and no message leaves the machine.

## Limits

- 13 serious cases is a small number. A perfect score still allows a true miss rate of up to 21% (95% confidence).
- I wrote the messages, the answer key and the agent. Week 3 was new to the AI, but not independent of me. An HR professional should review the key.
- Each version was scored on one run.

## Run it

```bash
ollama pull qwen3:4b-instruct
python3 exam.py two_step --week 3
python3 build_page.py
```

No Python packages are needed. Made by Praneeth Narne with AI coding tools.
