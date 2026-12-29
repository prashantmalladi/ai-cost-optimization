
######################################################################
##### 1.2 Price the ladder##################
######################################################################
# from routing import Router, final_line

# # Two questions about the same policy area. One is a lookup. One needs a
# # multi-step derivation from the same documents.
# EASY = "How many days after delivery do I have to request a refund?"
# HARD = (
#     "I mistyped my password 3 times at 10:00 a.m. and 2 more times at 10:20 a.m. "
#     "Is my account locked?"
# )

# router = Router.from_config("config.yaml")

# # 1. Ask EASY and HARD on the weak tier, then on the strong tier
# #    (four calls in total).
# questions = {"EASY": EASY, "HARD": HARD}
# results = {}
# for name, question in questions.items():
#     for strategy in ("weak", "strong"):
#         results[(name, strategy)] = router.ask(question, strategy=strategy)

# # 2. For each result print: the strategy, the model that answered, prompt
# #    and completion tokens, cost in USD, and the final answer line.
# for (name, strategy), r in results.items():
#     print(
#         f"{name:<5} {strategy:<7} {r.model:<28} "
#         f"in={r.prompt_tokens:<5} out={r.completion_tokens:<4} "
#         f"${r.cost_usd:.6f}  {final_line(r.answer)}"
#     )

# # 3. Print how many times more the strong tier cost than the weak tier for
# #    the same question.
# for name in questions:
#     ratio = results[(name, "strong")].cost_usd / results[(name, "weak")].cost_usd
#     print(f"{name}: strong cost {ratio:.1f}x the weak tier")

# # Hint: router.ask(question, strategy="weak") returns a RouteResult.
# #       Useful fields: .model, .tier, .prompt_tokens, .completion_tokens,
# #       .cost_usd, .answer, .reason, .calls
# #       final_line(result.answer) is the text after "Answer:".
# #       strategy can be a tier (weak | mid | strong) or a router
# #       (gateway | deterministic | cascade | preference).



######################################################################
##### 1.3 Deterministic routing part 1: hard-coding rules in the gateway ##################
######################################################################

# from routing import Router

# router = Router.from_config("config.yaml")
# questions = [
#     "How long does expedited shipping take after pickup?",
#     "Uptime last month was exactly 99.0% and our subscription is $800 per month. How much service credit should we get?",
#     "Think step by step and explain why a 429 is not counted as downtime under the SLA.",
#     "Write a Python function that retries a request after a 429 using the Retry-After header.",
# ]
# for q in questions:
#     r = router.ask(q, strategy="gateway")
#     h = r.calls[0].headers
#     print(f"{h.get('x-litellm-complexity-router-tier'):<9} {h.get('x-litellm-complexity-router-score'):>6}  {r.model:<36} {q[:60]}")

######################################################################
##### 1.4 Deterministic routing #2: embedding routes##################
######################################################################
# from routing import Router

# router = Router.from_config("config.yaml")
# for q in [
#     "How long does expedited shipping take after pickup?",
#     "Uptime last month was exactly 99.0% and our subscription is $800 per month. How much service credit should we get?",
#     "I reset my password this morning. Did that also revoke my API keys?",
#     "What is the capital of France?",
# ]:
#     d = router.vector_router.route(q)
#     print(f"{str(d.route):<9} {d.score:.2f} → {d.tier:<6} | runner-up {d.scores[1][0]} {d.scores[1][1]:.2f} | {q[:60]}")

######################################################################
##### 1.5 Model cascade ##################
######################################################################
# from routing import Router, final_line

# router = Router.from_config("config.yaml")
# for q in [
#     "How many days after delivery do I have to request a refund?",
#     "I mistyped my password 3 times at 10:00 a.m. and 2 more times at 10:20 a.m. Is my account locked?",
# ]:
#     r = router.ask(q, strategy="cascade")
#     print(f"\n{q}\n  {r.reason}")
#     for c in r.calls:
#         print(f"  {c.purpose:<7} {c.tier:<6} in={c.prompt_tokens:<5} out={c.completion_tokens:<4} ${c.cost_usd:.5f}")
#     print(f"  total ${r.cost_usd:.5f}  →  {final_line(r.answer)}")


######################################################################
##### 2.1 Simple agent ##################
######################################################################
# import json
# from agents import Desk

# desk = Desk.from_config("config.yaml")
# ticket = json.load(open("fixtures/tickets.json"))["tickets"][2]["text"]

# r = desk.handle(ticket, mode="react")
# for i, c in enumerate(r.calls, 1):
#     print(i, c.purpose, c.tier, c.prompt_tokens, c.completion_tokens, f"${c.cost_usd:.4f}", [t["name"] for t in c.tool_calls])
# print(f"total: {r.llm_calls} calls, {r.prompt_tokens} prompt tokens, ${r.cost_usd:.4f}")
# print(r.answer)


######################################################################
##### 2.2 Plan first, then execute  ##################
######################################################################
# import json
# from agents import Desk

# desk = Desk.from_config("config.yaml")
# ticket = json.load(open("fixtures/tickets.json"))["tickets"][2]["text"]

# r = desk.handle(ticket, mode="plan")
# for s in r.plan:
#     print("step", s.id, s.depends_on, s.task[:100])
# for i, c in enumerate(r.calls, 1):
#     print(i, c.purpose, c.tier, c.prompt_tokens, c.completion_tokens, f"${c.cost_usd:.4f}", [t["name"] for t in c.tool_calls])
# print(f"total: {r.llm_calls} calls, {r.prompt_tokens} prompt tokens, ${r.cost_usd:.4f}", r.cost_by_tier())
# print(r.answer)


######################################################################
##### 2.3 Memory  ##################
######################################################################
# import json, re
# from agents import Session
# from routing import load_config

# turns = json.load(open("fixtures/session.json"))["turns"]
# for mode in ("full", "compact", "memory"):
#     session = Session(load_config("config.yaml"), mode=mode)
#     print(f"\n=== {mode} ===")
#     for i, t in enumerate(turns, 1):
#         turn = session.send(t["text"])
#         mark = ""
#         if "expect" in t:
#             mark = "PASS" if all(re.search(p, turn.answer, re.I) for p in t["expect"]) else "FAIL"
#         print(f"{i:>2} prompt={turn.calls[0].prompt_tokens:<5} history_kept={turn.history_messages_sent:<2} calls={len(turn.calls)} {mark:<4} {turn.answer[:70]}")
#         if turn.recalled:
#             print("      recalled:", turn.recalled)


######################################################################
##### 3.1 Hierarchical agent coordination with supervisor  ##################
######################################################################
# import json
# from agents import Desk

# desk = Desk.from_config("config.yaml")
# ticket = json.load(open("fixtures/tickets.json"))["tickets"][2]["text"]

# r = desk.handle(ticket, mode="team", supervisor="llm")
# for note in r.notes:
#     print("note:", note)
# for run in r.runs:
#     print(f"{run.agent:<9} [{run.tier:<6}] calls={len(run.calls)} ${run.cost_usd:.4f} tools={[t.split('(')[0] for t in run.tool_log]}")
# print(f"total: {r.llm_calls} calls, ${r.cost_usd:.4f}", r.cost_by_tier())
# print(r.answer)


######################################################################
##### 3.2 Agentic Routing without an LLM supervisor ##################
######################################################################
import json
from agents import Desk

desk = Desk.from_config("config.yaml")
ticket = json.load(open("fixtures/tickets.json"))["tickets"][2]["text"]

r = desk.handle(ticket, mode="team", supervisor="vector")
for note in r.notes:
    print("note:", note)
for run in r.runs:
    print(f"{run.agent:<9} [{run.tier:<6}] calls={len(run.calls)} ${run.cost_usd:.4f} tools={[t.split('(')[0] for t in run.tool_log]}")
print(f"total: {r.llm_calls} calls, ${r.cost_usd:.4f}", r.cost_by_tier())

