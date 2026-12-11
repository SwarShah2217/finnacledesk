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

1. 1->the desk takes user input and calls gemini api, it then gets the response from gemini and shows on the frontend and even shows credits used and time consumed. 2->We implemented RAG which divides the handbook into different rules, the AI uses this to provide proper related answers to doubts in policy, 3a-> the AI agent gets the rows from the csv only related to the user which is decided by asker id, although we havent implemented it throught the desk as of now. 3b -> The mcp server helps the ai choose wether to use RAG for the given input or to fetch the data with proper reasons. 6-> in this module i built an automated evaluation pipeline which recordes the responses from gemini ai call for given senarios and uses it to evaluate the code and PR in future which saves multiple AI calls needed in CI. It tells us if any condition is wrong and also gives proper stats.
2. we always dont know if it is right, still we see the rule from handbook like fin001 etc and confidence score and only real are shown like fin099 isnt shown. 6-> As we have recorded the gemini AI responses when the system worked correctly and have authenticated the final results, we use the same responses later. also we dont call AI to test it, we use the recorded answers, so these are correct.
3. 3a-> the ai agent is not allowed to see who is asking, it will also not get the raw csv, it cant request claims of any person or modify csv. 3b-> the agent cant see the questions about other users (they are pruned beforehand). AI cant loop more than 4 times. 4-> the ai cant directly read files, change database, this is made by keeping the checks in pure python. 5-> The AI agent cant approve or reject claims received to the manager, infact the AI doesnt even read what goes to the manager. the claims received to manager will remain with him only.
4. We retry exponentially. 1st takes 1sec wait, then 2nd takes 2sec wait then 3rd try takes 8second wait. If we dont get reply after 3 tries, we abort and see error message.
5. gemini gets the question in module 1, and in module 2 it gets question and 5 closest rules from our handbook. it should go. the whole handbook should not go. 3a-> model gets tools name and description. the tool never gets info like who is asking or the full csv etc.
6. we use vector, filtering etc. 3b-> We used lists and grqaphs. We use set to store (vendor,date) and we use this to check for duplicate bills. We convert the text into uppercase and no spaces before checking. 5-> We use algos like HMAC-SHA256 it is cryptographic hash function. it creates a 64 character signature that cant be reversed or changed to a new valid plaintext, hence it is very secure. We also use atomic sql update using where clause which only lets the 1st upf=date stay.
7. 1 answer includes the input and output cost. for approx, my 1 input was about 44 tokens and output was 37 so total 81 tockents costed. It takes about 1-5 seconds depending on the input/output. If it fails it is retried increasing time required. for module 2 - we implemented rag which has input + output tokens. for 3a and 3b input + tool fetch + loop + output. 4-> decide claim i spure python so it is fast and no ai is required. apart from that the gemini reads the image to get text this requires 1 api call. 6-> We use recorded gemini responses to perform evaluation, hence it takes no new API calls.
8. in mod 1 we did basic question reaches gemini and we get answer, in mod 2 we added rag and gave handbook, it is seperated in 12 rules and then closest 5 are found acc. our input and sent to gemini. 3b-> the guard_refusal finds staff ids and compares with asker ids, if it doesnt match, ai calls are not made. agent.answer is a langGraph Stategraph loops between asking gemini and callling tols and stop if 4 calls are made or an text answer is received from gemini. We used provided prompts and gave it to kiro, answered questions it followed guide and given materials from github. 4-> decide claim is pure python it checks 3 financial rules: 30 day, duplicate and meal limit by grade and returns approved, refused or manager approval needed. 5-> With the help of krio we implemented 4 functions sign() for the HMAC signatures, make_token() for the signed_approval link, check_token verifies links validity and record_desicion records only the first click making it secure. 6-> I added 2 evaluation senarios 1 for normal approval or receipt and the other where the request is to be dont by the manager to review.