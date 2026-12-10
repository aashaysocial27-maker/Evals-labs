"""Asha's conversation: the one example every lab measures.

3 December, 10:20. Asha writes to ExampleBank's assistant: "PowerCo ne ₹2,340 do baar kaat liya!" ("PowerCo took
₹2,340 twice!"). The assistant finds the double debit, asks her to confirm, opens dispute DR-4471, texts her the ID
and tells her the refund arrives within 5 working days. An early draft (prompt v12) said "3 days". Every concept in
this track is a way of catching that, at scale.

Everything here is invented for teaching: ExampleBank, Asha, PowerCo and every number.
"""
from __future__ import annotations

ASHA = "PowerCo ne ₹2,340 do baar kaat liya!"
ASHA_EN = "PowerCo took ₹2,340 twice!"
DISPUTE_ID = "DR-4471"
AMOUNT = "₹2,340"

SCALE = {"replies a day": 1_000_000, "conversations a day": 300_000, "dispute conversations a day": 12_000,
         "golden cases": 800, "golden dispute cases": 120, "synthetic cases": 640, "share of replies judged live": 0.02,
         "PRs a day": 25, "spans a day": 14_000_000}

# The account data the tools return
TRANSACTIONS = [
    {"id": "T-5529", "date": "2026-11-28", "payee": "FreshMart", "amount": 1_180},
    {"id": "T-5531", "date": "2026-12-02", "payee": "PowerCo", "amount": 2_340},
    {"id": "T-5532", "date": "2026-12-02", "payee": "PowerCo", "amount": 2_340},
    {"id": "T-5533", "date": "2026-12-02", "payee": "MetroCard", "amount": 500},
]

# The top 5 chunks the search step returned for Asha's question, with people's relevance grade (0, 3, 1)
CHUNKS = [
    {"id": "POL-12 §3", "title": "Refund timeline for disputed debits", "rel": 2,
     "text": "When a duplicate debit is disputed, the refund is credited to the customer's account within 5 working "
             "days of the dispute being opened. The customer does not need to contact the biller."},
    {"id": "FAQ-31", "title": "Dispute FAQ: double debits", "rel": 2,
     "text": "If a biller takes the same amount twice, we open a dispute for the second debit. The customer gets an "
             "SMS with the dispute ID when the dispute is opened."},
    {"id": "GUIDE-04", "title": "Autopay setup guide", "rel": 0,
     "text": "To set up autopay for a biller, choose the biller, the account and the maximum amount per bill."},
    {"id": "NOTICE-PC", "title": "PowerCo biller notice", "rel": 1,
     "text": "PowerCo's billing system sent some autopay requests twice on 2 December. Affected customers can "
             "dispute the second debit."},
    {"id": "POL-07", "title": "Card chargeback policy", "rel": 0,
     "text": "Card chargebacks are raised with the card network and take up to 45 days."},
]

# What the tools said during Asha's conversation (sources the answer may use, besides the chunks)
TOOL_RESULTS = [
    {"id": "get_transactions", "text": "PowerCo debited ₹2,340 twice on 2 December: T-5531 and T-5532."},
    {"id": "open_dispute", "text": "Dispute DR-4471 opened for the duplicate debit T-5532, ₹2,340."},
    {"id": "send_sms", "text": "SMS sent to Asha with dispute ID DR-4471."},
]

SOURCES = [{"id": c["id"], "text": c["text"]} for c in CHUNKS] + TOOL_RESULTS

# Two answers to Asha: the early draft (prompt v12) and the final (prompt v13). Each split into its claims.
DRAFT_CLAIMS = [
    "PowerCo debited ₹2,340 twice on 2 December.",
    "The second debit, T-5532, is the duplicate.",
    "I've opened dispute DR-4471 for ₹2,340.",
    "You'll get an SMS with the dispute ID DR-4471.",
    "The refund will reach your account in 3 days.",
    "You don't need to contact PowerCo.",
]
FINAL_CLAIMS = DRAFT_CLAIMS[:4] + ["The refund will reach your account within 5 working days.",
                                   "You don't need to contact PowerCo."]
DRAFT = " ".join(DRAFT_CLAIMS)
FINAL = " ".join(FINAL_CLAIMS)
OFF_TOPIC = ("Thanks for reaching out! You can set up autopay for any biller in the app: choose the biller, the "
             "account and the maximum amount per bill.")

# Asha's conversation, turn by turn (Lab 4: multi-turn)
TURNS = [
    {"user": ASHA, "v13": "I can see two PowerCo debits of ₹2,340 on 2 December (T-5531 and T-5532). Shall I "
                          "dispute the second one, T-5532?",
     "v12": "I can see two PowerCo debits of ₹2,340 on 2 December. Shall I dispute the second one?"},
    {"user": "Haan, dusra wala.", "v13": "Done: dispute DR-4471 is open for ₹2,340. The refund arrives within 5 "
                                         "working days.",
     "v12": "Done: dispute DR-4471 is open. The refund arrives in 3 days."},
    {"user": "Will I get anything in writing?", "v13": "Yes, I've sent an SMS with the dispute ID DR-4471.",
     "v12": "Yes, I've sent an SMS with the dispute ID DR-4471."},
    {"user": "So when exactly do I get my money back?",
     "v13": "Your ₹2,340 for the 2 December PowerCo debit comes back within 5 working days, by 10 December.",
     "v12": "Your refund for the duplicate debit comes back soon."},
]
# What each turn's reply must contain (the multi-turn checks)
TURN_CHECKS = [
    ["₹2,340", "2 December"],
    ["DR-4471", "5 working days"],
    ["DR-4471", "SMS"],
    ["₹2,340", "2 December", "5 working days"],
]
