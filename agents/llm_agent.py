"""
LLMBaseline: an LLM-only agent for ARC-AGI-3 (the project's expected "Weak AI").

Each turn the LLM sees the current 64x64 grid as compact text, a short history
of its own recent moves and what they changed, and its own last guess about the
rules. It picks one action and writes that guess down as a hypothesis in the
shared H = (W, G, P, C) format (World rules, Goal, Prediction, Confidence), so
its reasoning is visible and comparable with Group 2's quantum search.

There is no search and no planning beyond what the LLM does in its head. That
is the point: it is the "LLM alone" arm of the experiment.

Provider: any OpenAI-compatible endpoint, chosen with LLM_PROVIDER (default
"anthropic", i.e. Claude; presets in PROVIDERS below). Each setting can be overridden:
    LLM_API_KEY        the key; defaults to the preset's own secret name
                       (e.g. MISTRAL_API_KEY). From a secret, never in code.
    LLM_BASE_URL       endpoint
    LLM_MODELS         comma list, tried in order
    LLM_MIN_INTERVAL   seconds between calls (keeps inside free-tier limits)

If a model runs out of quota, the agent moves to the next model in the list. If
no model answers, it falls back to a simple heuristic move and records that, so
the results never overstate what the LLM did.

The helpers at the top are pure (no network, no ARC imports) so they can be
unit tested offline.
"""
import json
import os
import re
import time
from collections import Counter

# Provider presets, shared by the GitHub workflow and the Colab notebook.
#   reasoning: value for reasoning_effort, or None to not send it
#   json_mode: ask the API for a JSON object reply (fewer unusable replies)
PROVIDERS = {
    # Claude via Anthropic's OpenAI-compatible endpoint. It rejects json_object
    # response_format and ignores reasoning_effort; Claude 5 models think by default.
    "anthropic": {"base_url": "https://api.anthropic.com/v1/", "key_name": "ANTHROPIC_API_KEY",
                  "models": "claude-haiku-5-5",
                  "min_interval": 1.0, "reasoning": None, "json_mode": False,
                  "max_tokens": 8000},
    "mistral": {"base_url": "https://api.mistral.ai/v1", "key_name": "MISTRAL_API_KEY",
                "models": "mistral-large-latest,mistral-medium-latest,mistral-small-latest",
                "min_interval": 2.5, "reasoning": None, "json_mode": True},
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
               "key_name": "GEMINI_API_KEY",
               "models": "gemini-3.1-flash-lite,gemini-3-flash-preview,gemini-2.5-flash,gemini-3.5-flash",
               "min_interval": 10, "reasoning": "low", "json_mode": False},
    "nvidia": {"base_url": "https://integrate.api.nvidia.com/v1", "key_name": "NVIDIA_API_KEY",
               "models": "meta/llama-3.3-70b-instruct",
               "min_interval": 2, "reasoning": None, "json_mode": False},
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_name": "GROQ_API_KEY",
             "models": "openai/gpt-oss-120b,llama-3.3-70b-versatile",
             "min_interval": 3, "reasoning": None, "json_mode": True},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_name": "OPENROUTER_API_KEY",
                   "models": "openrouter/free",
                   "min_interval": 4, "reasoning": None, "json_mode": False},
    "openai": {"base_url": "https://api.openai.com/v1", "key_name": "OPENAI_API_KEY",
               "models": "gpt-4o-mini",
               "min_interval": 1, "reasoning": None, "json_mode": True},
}
DEFAULT_PROVIDER = "anthropic"

# USD per million tokens (input, output), for the per-run spending cap
PRICES_PER_MTOK = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}


def price_for(model):
    for name, p in PRICES_PER_MTOK.items():
        if str(model).startswith(name):
            return p
    return None
DEFAULT_BASE_URL = PROVIDERS["gemini"]["base_url"]
# Flash-Lite first: it is the high-volume model, and gemini-3.5-flash's free
# daily quota (about 20 requests, observed) cannot cover a 40-move game alone.
DEFAULT_MODELS = "gemini-3.1-flash-lite,gemini-3-flash-preview,gemini-2.5-flash,gemini-3.5-flash"
HEX = "0123456789abcdef"
HISTORY_LEN = 12

ACTION_HELP = {
    "ACTION1": "simple input 1 (often Up)",
    "ACTION2": "simple input 2 (often Down)",
    "ACTION3": "simple input 3 (often Left)",
    "ACTION4": "simple input 4 (often Right)",
    "ACTION5": "simple input 5 (often interact / select)",
    "ACTION6": "click one cell: needs x (column) and y (row), each 0-63",
    "ACTION7": "simple input 7 (often undo)",
}

SYSTEM_PROMPT = """You are playing an unknown turn-based puzzle game on a 64x64 grid.
Nobody tells you the rules or the goal. Work them out like a scientist: keep a
small set of competing hypotheses, test them with actions, and drop the ones the
evidence refutes.

Each cell holds a color from 0 to 15, written as one hex character (0-9, a-f).
Finishing a level raises levels_completed. GAME_OVER means you failed and the
game restarts. Be efficient: every action counts.

Reply with ONLY one JSON object and no other text:
{"hypotheses": [
   {"id": "H1", "W": "what you think the rules are",
    "G": "what you think the goal is", "C": 0.5,
    "predict": {"changes": true, "where": [row0, col0, row1, col1]}}
 ],
 "test": "H1",
 "action": "ACTION1", "x": null, "y": null}

Rules:
- Keep 1 to 3 active hypotheses that make different claims.
- A hypothesis keeps the same id for as long as you hold it, even when its
  confidence changes. Only a genuinely new claim gets a new id (the next unused
  number). Never bring back the id of a hypothesis you dropped.
- Every hypothesis predicts what your chosen action will do: "changes" is true
  if the grid will change, false if not; "where" is the smallest rectangle you
  expect to change (rows and columns 0-63, inclusive). A rectangle covering most
  of the grid says almost nothing: use null if you cannot localize the change.
- After each move you are told which predictions were right. Drop or replace a
  refuted hypothesis; keep one only if you have a specific reason, and say why
  in its W.
- "test" is the id of the hypothesis this action is meant to test.
- C is your confidence in that hypothesis, 0 to 1.
- Choose only from the available actions. For ACTION6 set x (column) and y (row)
  as integers 0-63; otherwise leave x and y null."""


# ---------------------------------------------------------------- pure helpers

def grid_to_text(grid):
    """64x64 ints -> text with a column ruler and row numbers, one char per cell."""
    if not grid:
        return "(empty grid)"
    width = len(grid[0])
    tens = "".join(str((c // 10) % 10) for c in range(width))
    units = "".join(str(c % 10) for c in range(width))
    lines = ["    " + tens, "    " + units]
    for r, row in enumerate(grid):
        cells = "".join(HEX[v] if isinstance(v, int) and 0 <= v < 16 else "?" for v in row)
        lines.append(f"{r:02d}  {cells}")
    return "\n".join(lines)


def diff_cells(prev, cur):
    """How many cells changed between two grids, and where (bounding box)."""
    if prev is None or cur is None:
        return None
    if len(prev) != len(cur) or any(len(a) != len(b) for a, b in zip(prev, cur)):
        return {"changed": -1, "bbox": None}   # shape changed: treat as a big change
    rows, cols, n = [], [], 0
    for r, (a, b) in enumerate(zip(prev, cur)):
        for c, (x, y) in enumerate(zip(a, b)):
            if x != y:
                n += 1
                rows.append(r)
                cols.append(c)
    bbox = (min(rows), min(cols), max(rows), max(cols)) if n else None
    return {"changed": n, "bbox": bbox}


def describe_change(diff, state, levels_before, levels_after):
    if levels_after > levels_before:
        return f"LEVEL COMPLETED (levels {levels_before} -> {levels_after})"
    if state == "GAME_OVER":
        return "GAME_OVER"
    if diff is None:
        return "unknown change"
    if diff["changed"] == -1:
        return "grid size changed"
    if diff["changed"] == 0:
        return "nothing changed"
    r0, c0, r1, c1 = diff["bbox"]
    return f"{diff['changed']} cells changed in rows {r0}-{r1}, cols {c0}-{c1}"


def build_user_prompt(grid, state, levels, win_levels, available, history, notes, verdicts=None):
    acts = "\n".join(f"- {a}: {ACTION_HELP.get(a, 'simple input')}" for a in available)
    if history:
        hist = "\n".join(f"{i + 1}. {h['action']} -> {h.get('effect') or 'pending'}"
                         for i, h in enumerate(history[-HISTORY_LEN:]))
    else:
        hist = "(no actions yet)"
    prev = json.dumps(notes) if notes else "(none yet)"
    goal = f"{levels} of {win_levels}" if win_levels else f"{levels}"
    checked = verdicts or "(nothing to check yet)"
    return (f"State: {state}\nLevels completed: {goal}\n\n"
            f"Available actions:\n{acts}\n\n"
            f"Your recent actions and what happened (oldest first):\n{hist}\n\n"
            f"Your hypotheses from last turn:\n{prev}\n\n"
            f"Checked against what your last action actually did:\n{checked}\n\n"
            f"Current grid (x = column from the ruler, y = row number):\n"
            f"{grid_to_text(grid)}\n\nReply with the JSON object only.")


def _normalize_action(raw):
    s = re.sub(r"[\s_-]", "", str(raw or "")).upper()
    if s.isdigit():
        s = "ACTION" + s
    return s


def _clip_int(v):
    try:
        return max(0, min(63, int(round(float(v)))))
    except (TypeError, ValueError):
        return None


def _parse_where(v):
    if not isinstance(v, (list, tuple)) or len(v) != 4:
        return None
    vals = [_clip_int(x) for x in v]
    if any(x is None for x in vals):
        return None
    r0, c0, r1, c1 = vals
    return [min(r0, r1), min(c0, c1), max(r0, r1), max(c0, c1)]


def _parse_bool(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, str) and v.strip().lower() in ("true", "false", "yes", "no"):
        return v.strip().lower() in ("true", "yes")
    return None


def _describe_prediction(pred):
    if pred.get("changes") is None:
        return "no checkable prediction"
    if not pred["changes"]:
        return "predicts no change"
    w = pred.get("where")
    return f"predicts a change in rows {w[0]}-{w[2]}, cols {w[1]}-{w[3]}" if w else "predicts a change"


def parse_reply(text, available, max_hypotheses=3):
    """Turn the LLM's reply into {action, x, y, hypotheses, test, hypothesis}, or None.

    hypotheses: up to max_hypotheses of {id, W, G, C, predict: {changes, where}}
    hypothesis: the tested one in the shared H = (W, G, P, C) form"""
    if not text:
        return None
    t = re.sub(r"```(?:json)?", "", text).strip()
    obj = None
    start, end = t.find("{"), t.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(t[start:end + 1])
        except json.JSONDecodeError:
            obj = None
    if not isinstance(obj, dict):
        m = re.search(r"ACTION\s*([1-7])", t, re.IGNORECASE)   # last resort
        if not m:
            return None
        obj = {"action": "ACTION" + m.group(1)}

    action = _normalize_action(obj.get("action"))
    if action not in available:
        return None
    x = y = None
    if action == "ACTION6":
        x, y = _clip_int(obj.get("x")), _clip_int(obj.get("y"))

    raw = obj.get("hypotheses")
    if not isinstance(raw, list):                       # old single-hypothesis format
        raw = [dict(obj.get("hypothesis") or {}, id="H1")] if isinstance(obj.get("hypothesis"), dict) else []
    hyps, seen = [], set()
    for k, h in enumerate(raw):
        if not isinstance(h, dict):
            continue
        hid = re.sub(r"[^A-Za-z0-9_]", "", str(h.get("id") or f"H{k + 1}"))[:12].upper() or f"H{k + 1}"
        if hid in seen:
            continue
        seen.add(hid)
        try:
            c = max(0.0, min(1.0, float(h.get("C", 0.5))))
        except (TypeError, ValueError):
            c = 0.5
        pr = h.get("predict") if isinstance(h.get("predict"), dict) else {}
        pred = {"changes": _parse_bool(pr.get("changes")), "where": _parse_where(pr.get("where"))}
        if pred["changes"] is False:
            pred["where"] = None
        hyps.append({"id": hid, "W": str(h.get("W", ""))[:400], "G": str(h.get("G", ""))[:300],
                     "C": round(c, 3), "predict": pred,
                     "P": str(h.get("P", ""))[:300]})
        if len(hyps) >= max_hypotheses:
            break

    test = re.sub(r"[^A-Za-z0-9_]", "", str(obj.get("test") or "")).upper()
    tested = next((h for h in hyps if h["id"] == test), hyps[0] if hyps else None)
    hyp = ({"W": tested["W"], "G": tested["G"],
            "P": tested["P"] or _describe_prediction(tested["predict"]), "C": tested["C"]}
           if tested else {"W": "", "G": "", "P": "", "C": 0.5})
    for h in hyps:
        h.pop("P", None)
    return {"action": action, "x": x, "y": y, "hypotheses": hyps,
            "test": tested["id"] if tested else None, "hypothesis": hyp}


def check_predictions(hypotheses, diff):
    """Check each hypothesis's prediction against what the move actually did.

    Returns {id: True (confirmed) | False (refuted) | None (not checkable)}.
    A predicted change is confirmed only if the grid changed and, when a
    rectangle was given, the rectangle overlaps the cells that really changed."""
    out = {}
    for h in hypotheses or []:
        pred = h.get("predict") or {}
        if diff is None or pred.get("changes") is None:
            out[h["id"]] = None
            continue
        changed = diff["changed"] != 0
        if not pred["changes"]:
            out[h["id"]] = not changed
        elif not changed:
            out[h["id"]] = False
        elif pred.get("where") and diff.get("bbox"):
            r0, c0, r1, c1 = pred["where"]
            a0, b0, a1, b1 = diff["bbox"]
            out[h["id"]] = not (r1 < a0 or a1 < r0 or c1 < b0 or b1 < c0)
        else:
            out[h["id"]] = True
    return out


def describe_verdicts(hypotheses, verdicts, diff):
    if not hypotheses:
        return None
    seen = describe_change(diff, "", 0, 0) if diff is not None else "unknown"
    lines = [f"Observed: {seen}."]
    for h in hypotheses:
        v = verdicts.get(h["id"])
        tag = "CONFIRMED" if v else ("REFUTED" if v is False else "not checkable")
        lines.append(f"- {h['id']} {_describe_prediction(h.get('predict') or {})}: {tag}")
    return "\n".join(lines)


def classify_error(exc):
    """Sort an API error into what the client should do about it."""
    status = getattr(exc, "status_code", None)
    body = getattr(exc, "body", None)
    msg = (str(exc) + " " + (json.dumps(body) if body is not None else "")).lower()
    if "api key not valid" in msg or "api_key_invalid" in msg or status in (401, 402):
        return "fatal"                   # bad key, or billing (no plan / out of credits)
    if status == 429 or "resource_exhausted" in msg or "quota" in msg:
        if re.search(r"limit:\s*0\b", msg):
            return "skip_model"          # model has no free quota on this account
        return "daily_quota" if "perday" in msg or "per day" in msg else "rate_limit"
    if status in (400, 422) and any(w in msg for w in ("reasoning", "thinking", "response_format")):
        return "bad_param"
    if status in (403, 404) or "not found" in msg or "is not supported" in msg:
        return "skip_model"
    return "transient"


def retry_after_seconds(exc, attempt):
    """Use the server's suggested wait if it gave one, else back off."""
    msg = str(exc) + " " + json.dumps(getattr(exc, "body", None) or "")
    m = re.search(r"retry in ([\d.]+)\s*s", msg, re.IGNORECASE) or \
        re.search(r'"retryDelay":\s*"([\d.]+)s"', msg)
    if m:
        return min(65.0, float(m.group(1)) + 1.0)
    return min(60.0, 15.0 * (attempt + 1))


class LLMClient:
    """Paced, retrying chat client over an OpenAI-compatible endpoint."""

    def __init__(self, api_key, base_url=DEFAULT_BASE_URL, models=None,
                 min_interval=10.0, max_retries=2, client=None,
                 sleep=time.sleep, clock=time.monotonic,
                 reasoning="low", json_mode=False, max_tokens=None, max_usd=None):
        if client is None:
            from openai import OpenAI
            client = OpenAI(api_key=api_key, base_url=base_url, max_retries=0, timeout=60)
        self.client = client
        self.models = [m.strip() for m in (models or DEFAULT_MODELS.split(",")) if m.strip()]
        self.dead = set()          # models skipped for the rest of the run (quota, missing)
        self.min_interval = min_interval
        self.max_retries = max_retries
        self.sleep, self.clock = sleep, clock
        self._last = None
        self.reasoning = reasoning           # None = do not send reasoning_effort
        self.json_mode = json_mode
        self.max_tokens = max_tokens
        self.max_usd = max_usd       # stop calling once this run has spent this much
        self.spent_usd = 0.0
        self.capped = False
        self.calls = 0
        self.tokens_in = 0
        self.tokens_out = 0
        self.errors = Counter()
        self.models_used = Counter()
        self.last_error = None

    @property
    def exhausted(self):
        return self.capped or all(m in self.dead for m in self.models)

    def _pace(self):
        if self._last is not None:
            wait = self.min_interval - (self.clock() - self._last)
            if wait > 0:
                self.sleep(wait)
        self._last = self.clock()

    def complete(self, system, user):
        """Return (text, model) or (None, None) if no model answered this turn.

        Models are tried in list order. A model that runs out of daily quota or
        does not exist is dropped for the rest of the run. A model that is only
        busy (rate limited, overloaded, timing out) is skipped for this turn
        only, and the next model is tried instead."""
        if self.exhausted:                     # spending cap reached or no model left
            return None, None
        for model in self.models:
            if model in self.dead:
                continue
            attempt = 0
            while attempt < self.max_retries:
                self._pace()
                kwargs = {"model": model,
                          "messages": [{"role": "system", "content": system},
                                       {"role": "user", "content": user}]}
                if self.reasoning:
                    kwargs["reasoning_effort"] = self.reasoning   # keep thinking short and fast
                if self.json_mode:
                    kwargs["response_format"] = {"type": "json_object"}
                if self.max_tokens:
                    kwargs["max_tokens"] = self.max_tokens
                try:
                    resp = self.client.chat.completions.create(**kwargs)
                    text = resp.choices[0].message.content or ""
                    # routers (e.g. openrouter/free) report the model that really answered
                    used = getattr(resp, "model", None) or model
                    usage = getattr(resp, "usage", None)
                    tin = getattr(usage, "prompt_tokens", 0) or 0
                    tout = getattr(usage, "completion_tokens", 0) or 0
                    self.tokens_in += tin
                    self.tokens_out += tout
                    price = price_for(used)
                    if price:
                        self.spent_usd += tin / 1e6 * price[0] + tout / 1e6 * price[1]
                    if self.max_usd and self.spent_usd >= self.max_usd and not self.capped:
                        self.capped = True
                        print(f"[llm] spending cap reached (${self.spent_usd:.2f} of ${self.max_usd:.2f}); "
                              "no more LLM calls this run", flush=True)
                    self.calls += 1
                    self.models_used[used] += 1
                    return text, used
                except Exception as e:   # noqa: BLE001 - every API error is sorted below
                    kind = classify_error(e)
                    self.errors[kind] += 1
                    # print quota errors in full: they name the exact limit hit
                    width = 1500 if kind in ("daily_quota", "skip_model", "fatal") else 300
                    self.last_error = f"{model}: {type(e).__name__}: {str(e)[:width]}"
                    print(f"[llm] {kind}: {self.last_error}", flush=True)
                    if kind == "fatal":
                        self.dead.update(self.models)        # bad key: stop calling
                        return None, None
                    if kind == "bad_param" and (self.reasoning or self.json_mode):
                        # endpoint rejected an optional parameter: drop it and retry, no penalty
                        if "response_format" in str(e).lower() and self.json_mode:
                            self.json_mode = False
                        else:
                            self.reasoning = None
                        continue
                    if kind in ("daily_quota", "skip_model"):
                        print(f"[llm] dropping {model} for the rest of the run", flush=True)
                        self.dead.add(model)
                        break
                    attempt += 1
                    if attempt < self.max_retries:
                        self.sleep(retry_after_seconds(e, attempt) if kind == "rate_limit" else 5.0)
                    else:
                        print(f"[llm] {model} busy, trying the next model for this turn", flush=True)
        return None, None

    def stats(self):
        return {"calls": self.calls, "spent_usd": round(self.spent_usd, 4),
                "capped": self.capped, "tokens_in": self.tokens_in,
                "tokens_out": self.tokens_out, "errors": dict(self.errors),
                "models_used": dict(self.models_used),
                "models_dropped": sorted(self.dead),
                "models_exhausted": self.exhausted, "last_error": self.last_error}


# ------------------------------------------- the Agent (needs the ARC agents repo)
try:
    from arcengine import GameAction, GameState
    from agents.templates.arc_hypothesis_agent import (
        HypothesisAgent, available_actions, decide_action)

    class LLMBaseline(HypothesisAgent):
        """LLM alone picks every move. Logs exactly like the other agents."""

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.provider = (os.getenv("LLM_PROVIDER") or DEFAULT_PROVIDER).strip().lower()
            preset = PROVIDERS.get(self.provider, PROVIDERS[DEFAULT_PROVIDER])
            key = os.getenv("LLM_API_KEY") or os.getenv(preset["key_name"])
            self.model_list = os.getenv("LLM_MODELS") or preset["models"]
            self.llm = LLMClient(
                api_key=key,
                base_url=os.getenv("LLM_BASE_URL") or preset["base_url"],
                models=self.model_list.split(","),
                min_interval=float(os.getenv("LLM_MIN_INTERVAL") or preset["min_interval"]),
                reasoning=preset["reasoning"], json_mode=preset["json_mode"],
                max_tokens=preset.get("max_tokens"),
                max_usd=float(os.getenv("LLM_MAX_USD")) if os.getenv("LLM_MAX_USD") else None,
            ) if key else None
            print(f"[llm] provider={self.provider} models={self.model_list}", flush=True)
            if self.llm is None:
                print(f"[llm] no LLM_API_KEY / {preset['key_name']} set: every move is a fallback", flush=True)
            self.history = []
            self.notes = None
            self._pending_hyps = None     # hypotheses whose predictions the next frame will check
            self._verdict_text = None
            self._prev_grid = None
            self._prev_levels = 0
            self.counts = Counter()

        def _record_effect(self, latest_frame, grid):
            levels = getattr(latest_frame, "levels_completed", 0) or 0
            if self.history and self.history[-1].get("effect") is None:
                self.history[-1]["effect"] = describe_change(
                    diff_cells(self._prev_grid, grid), latest_frame.state.name,
                    self._prev_levels, levels)
            self._prev_levels = levels

        def decide(self, latest_frame):
            grid = latest_frame.frame[-1] if latest_frame.frame else None
            # check last turn's predictions against what the move actually did, and
            # attach the verdicts to that move's log entry
            if self._pending_hyps:
                diff = diff_cells(self._prev_grid, grid)
                verdicts = check_predictions(self._pending_hyps, diff)
                if self.metrics_log and self.metrics_log[-1].get("decided_by") == "llm":
                    self.metrics_log[-1]["hyp_checks"] = verdicts
                self._verdict_text = describe_verdicts(self._pending_hyps, verdicts, diff)
            else:
                self._verdict_text = None
            self._pending_hyps = None
            self._record_effect(latest_frame, grid)

            if latest_frame.state in (GameState.NOT_PLAYED, GameState.GAME_OVER):
                if latest_frame.state is GameState.GAME_OVER:
                    self.history.append({"action": "RESET", "effect": "game restarted"})
                self._prev_grid = None
                self._extra_log = {"decided_by": "rule"}
                return GameAction.RESET, []

            avail = available_actions(latest_frame)
            names = [a.name for a in avail]
            parsed, model = None, None
            if self.llm is not None and not self.llm.exhausted:
                user = build_user_prompt(
                    grid, latest_frame.state.name,
                    getattr(latest_frame, "levels_completed", 0),
                    getattr(latest_frame, "win_levels", 0),
                    names, self.history, self.notes, self._verdict_text)
                text, model = self.llm.complete(SYSTEM_PROMPT, user)
                parsed = parse_reply(text, names) if text is not None else None
                if text is not None and parsed is None:
                    self.counts["invalid_replies"] += 1

            if parsed:
                self.counts["llm_moves"] += 1
                action = next(a for a in avail if a.name == parsed["action"])
                if action.name == "ACTION6" and parsed["x"] is not None and parsed["y"] is not None:
                    self._next_xy = (parsed["x"], parsed["y"])
                self.notes = parsed["hypotheses"] or parsed["hypothesis"]
                self._pending_hyps = parsed["hypotheses"]
                hyps = parsed["hypotheses"] or [parsed["hypothesis"]]
                label = action.name + (f"({parsed['x']},{parsed['y']})" if action.name == "ACTION6" else "")
                self._extra_log = {"decided_by": "llm", "model": model,
                                   "hypothesis": parsed["hypothesis"],
                                   "hyps": parsed["hypotheses"], "test": parsed["test"]}
            else:
                self.counts["fallback_moves"] += 1
                action, hyps = decide_action(latest_frame, self.action_stats)
                label = action.name
                self._extra_log = {"decided_by": "fallback"}

            self.history.append({"action": label, "effect": None})
            self._prev_grid = grid
            return action, hyps

        def extra_metrics(self):
            out = {**super().extra_metrics(), "agent": "llm",
                   "llm": {"provider": self.provider, "model_list": self.model_list,
                           **dict(self.counts)}}
            if self.llm is not None:
                out["llm"].update(self.llm.stats())
            return out

except Exception as _e:   # ARC agents repo missing or broken (offline unit tests)
    LLMBaseline = None
    IMPORT_ERROR = _e
