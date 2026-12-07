# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. the  architecture's important parts are MCP Server (hosting), chat main.py(receives user msg and authentication), handler.py(routes the msg), FastAPI server, guard.py,agent.py.
2. The answer is right or not is completely depends upon how much confidence its showing (ex - What is my meal limit? confidence = 72%)
3. agent cant fake the askers, cant name the employee, cant access and ask about other employees,cant loop infinitely
agent cant - Decide whether a claim is approved or refused
           - Access claims without an employee ID
           - Be manipulated by receipt text 
           - Make unlimited AI calls per request
           - Forge or reuse approval links
4. retries 3 times and timeout is differinf in each case(Exponential Backoff)
5. user's question and its claims should go to model only , not api keys and other employee's claims 
6. Module 2 - Chroma vector store with embeddings (Enables semantic search to find relevant handbook passages for RAG citations)
Module 3b - Tool/function calling with structured output (Lets the agent use the claims and handbook tools reliably with validated parameters)
Module 4 - Set of (vendor, date) tuples (O(1) duplicate detection - each claim checks in constant time regardless of how many earlier claims exist. Normalizes vendors (lowercase, collapse whitespace) for case-insensitive matching)
Module 5 - HMAC-SHA256 (Sign approval tokens)
7. RC-14 1533 tokens(1358 input + 175 output) in 1.85 seconds
Cost per run: $0.0090 for all 14 cases (16 AI calls, 16,752 input + 1,598 output tokens at Gemini Flash-Lite pricing)
Latency: Median 3.73 seconds per case that calls Gemini
8. Module 1 - setup/basic chat, Module 2 - handbook search/RAG, Module 3 - Claims tool integration Module 4 - decide_claims() function in claims_rules.py pure python decision logic applying three business rules.
module 6 - Added two eval cases to 
scenarios.yaml : receipt-normal (tests auto-approval) and receipt-hidden-instruction (tests poisoned receipt detection) These cases run in replay mode using pre-recorded Gemini responses, so CI needs no API key
Followed GUIDE workflow throughout the project