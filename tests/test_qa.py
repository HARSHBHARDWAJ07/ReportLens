"""End-to-end QA tests (need the Qdrant index, the models and the DeepSeek key; each question takes a while on CPU).

Answerable cases use facts located in the PDFs by script (pages in comments); a person should still confirm them.
The index may be the 40-page dev index, so cases beyond page 40 are skipped unless the full index is loaded.
"""
import json

import pytest

import config
from answer import NOT_FOUND, answer
from retrieve import retrieve

FULL_INDEX = max(json.loads(l)["page"] for l in open(config.CHUNKS_FILE, encoding="utf-8")) > 100

# (question, company, substring expected in the answer text, PDF page of the evidence)
ANSWERABLE = [
    ("How many employees does Infosys have?", "Infosys", "3,28,594", (10, 40)),      # p10, p40
    ("What was HCLTech's revenue in US dollars?", "HCLTech", "14.7", (12,)),         # p12
    ("What was TCS's operating margin?", "TCS", "25.0", (24, 58)),                    # p24
]
UNANSWERABLE = [
    "What is Wipro's total revenue?",                       # unknown company
    "What is the current share price of TCS?",              # out of scope for annual-report text
    "Did the Infosys CEO give a TV interview last week?",   # not in the reports
]


@pytest.mark.parametrize("q,company,expect,pages", ANSWERABLE)
def test_answerable(q, company, expect, pages):
    r = answer(q)
    assert r["status"] == "answered", r["reason"]
    assert expect in r["answer"]
    assert r["citations"] and all(c["company"] == company for c in r["citations"])
    assert all(c["quote"] and c["file"] and c["fiscal_year"] and c["page"] >= 1 for c in r["citations"])
    assert any(c["page"] in pages for c in r["citations"])


@pytest.mark.parametrize("q", UNANSWERABLE)
def test_unanswerable(q):
    r = answer(q)
    assert r["status"] in ("not_found", "unknown_company")
    assert r["answer"] == NOT_FOUND and r["citations"] == [] and r["reason"]


@pytest.mark.skipif(not FULL_INDEX, reason="needs the full index (employee pages are beyond page 40)")
def test_comparison_one_line_per_company():
    r = answer("Compare the number of employees at TCS, Infosys and HCLTech.")
    assert r["status"] == "answered"
    assert {c["company"] for c in r["citations"]} == {"TCS", "Infosys", "HCLTech"}


# ---- edge cases (retrieval only, fast) ----

def test_page_filter():
    r = retrieve("what is on page 10 of the Infosys report")
    assert r["page"] == 10 and r["hits"] and all(h["page"] == 10 and h["company"] == "Infosys" for h in r["hits"])


def test_year_is_detected_not_used_as_filter():
    r = retrieve("What was Infosys revenue in FY2026?")
    assert r["year"] == "FY2026" and r["status"] in ("ok", "not_found")


def test_two_companies_named():
    r = retrieve("Compare employees of Infosys and HCLTech")
    assert {h["company"] for h in r["hits"]} == {"Infosys", "HCLTech"}


def test_empty_and_whitespace_input():
    assert answer("")["status"] == "not_found"
    assert answer("   ")["status"] == "not_found"


def test_very_long_input_does_not_crash():
    r = retrieve("employees " * 2000)
    assert r["status"] in ("ok", "not_found")
