"""Shared retrieval and bounded read-only tools. No database writes here."""

import os, json, math, hashlib, re, time, sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path
import httpx
from zh_tw import tw, fields

CACHE = Path(__file__).with_name("vectors.sqlite")
BASE = "https://generativelanguage.googleapis.com/v1beta/models/"


def clean(text):
    text = (
        tw(text).replace("雞旦", "雞蛋").replace("鸡蛋", "雞蛋").replace("鷄蛋", "雞蛋")
    )
    return re.sub(r"(?<=[0-9一二三四五六七八九十兩])(?:科|棵)(?=雞蛋|水餃)", "顆", text)


from monitoring.trace import note
from embeddings import embed, cosine
from tool_schemas import TOOLS
import embeddings, agent as planner, rag


def dense(docs, q, key):
    return embeddings.dense(docs, q, key, CACHE, embed)


def search(book, q, items, key="", limit=3):
    return rag.search(book, q, items, key, limit, dense=dense)


def agent(s, ctx, pic, key, model, book, ask):
    return planner.agent(s, ctx, pic, key, model, book, ask, search)
