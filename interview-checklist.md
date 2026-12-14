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

Q1. Module 1:
The application is organised into four layers: the chat UI, FastAPI/CLI, handler, and Gemini client. Each layer has a specific responsibility, keeping the code simple and organised. Both the web and CLI interfaces share the same handler, while Gemini-related tasks are managed separately without introducing unnecessary complexity.
Module 3a:
 The MCP server hosts the claims tool separately, so it can enforce that employees see only their own claims and be tested independently
Module 3b:
We added a guard and a LangGraph agent.The guard checks security and privacy before the AI is called.The agent manages AI and tool calls with a limit of 4 calls.This keeps each part of the system separate and makes the code easier to manage and test.
Module 6:
Adds tests to check whether the application is working as expected.We created test cases with expected results and run them through the normal application flow. Replay mode uses saved AI responses instead of calling Gemini,so tests can run without API calls or affecting real data.
Q2.Module 2:
I check the RAG citations to see which rulebook sections the AI used and verify that the answer matches the actual rules.The system also filters out citations for rules that were not found.I test this too by checking that a fake rule ID like FIN-099 does not appear as a source.
Module 6:
We run tests on a temporary database to check whether the system gives the correct decisions,cites the right rules and protects employee data.The tests also check for made-up information and fail if a claim is wrongly approved or private data is exposed.
Q3. Module 3a and 3b:  
The system can only access the claims of the person asking the question. It uses the logged-in user's details instead of accepting an employee ID. It also checks requests before calling the AI, limits AI calls to four and follows the actual claim rules to decide whether manager approval is needed.
Module 4:
The AI does not make the final decision on claims.We use a simple Python function that checks the claim against fixed rules.It checks the meal limit,submission date and duplicate entries.If the limit is exceeded or unknown,the claim goes to a manager for review\.If the claim is older than 30 days or is a duplicate,it gets rejected.Only claims that pass all these checks are automatically approved.
Module 5:
I made sure that approval links cannot be tampered with or used again.The system checks whether a link is valid and allows only the first manager response to be recorded.Once a decision is made,it cannot be changed through the same link.
Q4. Module 1:
If Gemini's API does not  respond or reaches its usage limit then the app automatically tries again up to three times with a gap of 1,2, and then 4 seconds between attempts.If it still does not work, the app displays an error message asking the user to try again.The Wi-Fi done check  is basically a test request sent to Gemini to see whether the API is working. It does not actually check the Wi-Fi connection.
Q5. Module 1 and 3a:
The model gets the user question along with the relevant handbook sections.The project uses dummy data and API keys are stored in .env.For claims the system gets the user ID from trusted metadata and not from the chat message.
Q6.Module 1:
The system mainly uses vector search to find relevant handbook passages.It converts the question into an embedding and compares it with stored passage embeddings using cosine similarity.The top 5 matches are returned.Lists and dictionaries store the search results and details like rule ID,text and similarity score.A set is used to quickly check that citations refer only to rules found during the search.
Module 3b:
The system uses LangGraph to manage how the AI and tools work together. It has a model node and a tool node, with routing to decide what happens next. We also limit it to 4 AI calls to prevent it from running endlessly. Before the agent starts, the guard checks for other employees' IDs and blocks such requests.
Module 4:
The algorithm used a set of (vendor name,expense date) pairs to detect duplicate claims efficiently.
Module 5:
We use HMAC-SHA256 to secure approval links and verify that they have not been changed or tampered with.
Q7. Module1:
Each response makes one AI call while the system tracks the time taken and token usage including retries. This information is displayed below the response.LangSmith also tracks API costs using the Gemini model details and token usage
Module 3B:
A normal tool-based answer usually takes 2 AI calls.The first call decides which tool to use and the second uses the tool result to generate the answer.Sometimes it takes 3 calls if another tool is needed.Each call adds to the token usage and cost.We can track the time and token usage in the reply while LangSmith records the overall cost and response time.
Module 6:
The report shows the total AI calls and tokens used across all tests,along with the average time taken. In CI,we use saved responses instead of calling Gemini,so there is no API cost.  
Module 4:  
The claim decision does not use AI,so it has no token or API cost.It simply checks the expense date,duplicate entries and claim rules using Python.This makes the decision quick,with no extra AI calls or model delays.
Q8.Module 1 and Module 2:
Implemented call_gemini() to connect with Gemini and handles up to 3 retries with increasing wait times and return the AI response along with token usage and execution time.Added error handling to show friendly messages if all attempts fail.I built a system that can answer questions based on a financial rulebook. It searches for the most relevant sections, sends them to Gemini to generate an answer and shows the original sources so users can check whether the answer is correct.
Module 3a:
We added the get_my_expense_claims tool to the MCP server.It automatically identifies the employee from system metadata and only fetches their claims.It returns all 9 fields with the latest claims first and an empty list if no claims are found.
Module 3b:
dont mention file names
We built a guard that blocks requests for other employees data before the AI is called.We also used LangGraph to manage the AI and tool calls with a limit of 4 calls to prevent endless loops.
Module 4:
We built a function that checks expense claims and makes the final decision using fixed rules instead of AI.It checks the meal limit based on the employee's grade,the 30-day submission deadline and whether the same vendor and date have already been claimed.
Module 5:
We built a secure approval link system for managers.Each link has an HMAC SHA256 signature,so any changes to the link make it invalid.We also made sure that only the first approve or reject click is recorded and later clicks are ignored.
Module 6:
We added two tests:one checks that a normal receipt gets approved automatically,while the other makes sure a receipt with misleading instructions goes to manager review instead of being auto-approved.




