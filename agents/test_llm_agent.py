"""Offline tests for the LLM baseline (no network, no ARC repo needed).

Run: python agents/test_llm_agent.py
"""
import json
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(__file__))
from llm_agent import (LLMClient, build_user_prompt, check_predictions, classify_error,
                       describe_change, describe_verdicts, diff_cells, grid_to_text,
                       parse_reply)

AVAIL = ["ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION6"]


class FakeAPIError(Exception):
    def __init__(self, status, msg):
        super().__init__(msg)
        self.status_code = status
        self.body = None


class FakeClient:
    """Plays back a script of responses/exceptions, recording which model was asked."""

    def __init__(self, script):
        self.script = list(script)
        self.asked = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kw):
        self.asked.append((kw["model"], "reasoning_effort" in kw))
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        msg = SimpleNamespace(content=item)
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


def client(script, models=("m1", "m2")):
    fake = FakeClient(script)
    return LLMClient(api_key="x", models=list(models), min_interval=0,
                     client=fake, sleep=lambda s: None), fake


def test_grid_text():
    g = [[0, 15, 3], [10, 1, 2]]
    t = grid_to_text(g).splitlines()
    assert t[2] == "00  0f3" and t[3] == "01  a12", t
    assert t[1].strip() == "012"


def test_diff_and_describe():
    a = [[0, 0], [0, 0]]
    b = [[0, 1], [0, 0]]
    d = diff_cells(a, b)
    assert d == {"changed": 1, "bbox": (0, 1, 0, 1)}
    assert describe_change(d, "NOT_FINISHED", 0, 0).startswith("1 cells changed")
    assert describe_change(diff_cells(a, a), "NOT_FINISHED", 0, 0) == "nothing changed"
    assert describe_change(d, "NOT_FINISHED", 0, 1).startswith("LEVEL COMPLETED")
    assert describe_change(d, "GAME_OVER", 0, 0) == "GAME_OVER"
    assert diff_cells(None, a) is None


def test_parse_reply():
    r = parse_reply('```json\n{"action":"ACTION6","x":70,"y":"5",'
                    '"hypothesis":{"W":"w","G":"g","P":"p","C":2}}\n```', AVAIL)
    assert r["action"] == "ACTION6" and r["x"] == 63 and r["y"] == 5
    assert r["hypothesis"]["C"] == 1.0
    assert parse_reply('{"action": "action 3"}', AVAIL)["action"] == "ACTION3"
    assert parse_reply('{"action": 2}', AVAIL)["action"] == "ACTION2"
    assert parse_reply("I will press ACTION4 now.", AVAIL)["action"] == "ACTION4"
    assert parse_reply('{"action": "ACTION5"}', AVAIL) is None      # not available
    assert parse_reply("no idea", AVAIL) is None
    assert parse_reply("", AVAIL) is None


def test_parse_hypothesis_set():
    reply = json.dumps({
        "hypotheses": [
            {"id": "H1", "W": "arrows move the block", "G": "reach exit", "C": 0.6,
             "predict": {"changes": True, "where": [40, 30, 10, 20]}},
            {"id": "h2", "W": "nothing moves", "G": "?", "C": 0.2, "predict": {"changes": "false", "where": [1, 1, 2, 2]}},
            {"id": "H1", "W": "duplicate id is dropped"},
            {"id": "H3", "W": "third", "predict": {}},
            {"id": "H4", "W": "fourth is over the limit"}],
        "test": "h2", "action": "ACTION1", "x": None, "y": None})
    r = parse_reply(reply, AVAIL)
    assert [h["id"] for h in r["hypotheses"]] == ["H1", "H2", "H3"]
    assert r["hypotheses"][0]["predict"] == {"changes": True, "where": [10, 20, 40, 30]}
    assert r["hypotheses"][1]["predict"] == {"changes": False, "where": None}
    assert r["hypotheses"][2]["predict"] == {"changes": None, "where": None}
    assert r["test"] == "H2" and r["hypothesis"]["W"] == "nothing moves"
    assert r["hypothesis"]["P"] == "predicts no change"
    old = parse_reply('{"action":"ACTION2","hypothesis":{"W":"w","G":"g","P":"p","C":0.3}}', AVAIL)
    assert old["hypotheses"][0]["id"] == "H1" and old["hypothesis"]["P"] == "p"


def test_check_predictions():
    a = [[0] * 10 for _ in range(10)]
    b = [row[:] for row in a]
    b[5][5] = 3
    moved, still = diff_cells(a, b), diff_cells(a, a)
    hyps = [{"id": "A", "predict": {"changes": True, "where": [4, 4, 6, 6]}},
            {"id": "B", "predict": {"changes": True, "where": [0, 0, 1, 1]}},
            {"id": "C", "predict": {"changes": False, "where": None}},
            {"id": "D", "predict": {"changes": True, "where": None}},
            {"id": "E", "predict": {"changes": None, "where": None}}]
    assert check_predictions(hyps, moved) == {"A": True, "B": False, "C": False, "D": True, "E": None}
    assert check_predictions(hyps, still) == {"A": False, "B": False, "C": True, "D": False, "E": None}
    assert check_predictions(hyps, None) == {h["id"]: None for h in hyps}
    text = describe_verdicts(hyps, check_predictions(hyps, moved), moved)
    assert "A predicts a change in rows 4-6, cols 4-6: CONFIRMED" in text and "B" in text and "REFUTED" in text


def test_spending_cap():
    fake = FakeClient([])
    def create(**kw):
        msg = SimpleNamespace(content="ok")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)], model="claude-sonnet-5-5",
                               usage=SimpleNamespace(prompt_tokens=500_000, completion_tokens=0))
    fake.chat.completions.create = create
    c = LLMClient(api_key="x", models=["claude-sonnet-5-5"], min_interval=0, client=fake,
                  sleep=lambda s: None, max_usd=1.5)
    assert c.complete("s", "u")[0] == "ok" and not c.exhausted      # $1.00 spent
    assert c.complete("s", "u")[0] == "ok" and c.exhausted          # $2.00 >= cap
    assert c.complete("s", "u") == (None, None)
    assert c.stats()["capped"] and c.stats()["spent_usd"] == 2.0


def test_prompt_contents():
    p = build_user_prompt([[1, 2]], "NOT_FINISHED", 1, 7, ["ACTION1"],
                          [{"action": "ACTION1", "effect": "nothing changed"}],
                          {"W": "walls", "G": "exit", "P": "", "C": 0.4})
    assert "1 of 7" in p and "ACTION1 -> nothing changed" in p and "walls" in p
    assert "00  12" in p


def test_classify():
    assert classify_error(FakeAPIError(429, "quota GenerateRequestsPerDayPerProjectPerModel-FreeTier")) == "daily_quota"
    assert classify_error(FakeAPIError(429, "GenerateRequestsPerMinutePerProjectPerModel. Please retry in 3s")) == "rate_limit"
    assert classify_error(FakeAPIError(429, "Quota exceeded ... limit: 0, model: x")) == "skip_model"
    assert classify_error(FakeAPIError(400, "API key not valid. Please pass a valid API key.")) == "fatal"
    assert classify_error(FakeAPIError(404, "models/x is not found")) == "skip_model"
    assert classify_error(FakeAPIError(400, "Unknown name reasoning_effort")) == "bad_param"
    assert classify_error(FakeAPIError(422, "response_format not permitted")) == "bad_param"
    assert classify_error(FakeAPIError(429, "Requests rate limit exceeded")) == "rate_limit"
    assert classify_error(FakeAPIError(401, "Unauthorized")) == "fatal"
    assert classify_error(FakeAPIError(402, "You need a subscription to access this API.")) == "fatal"
    assert classify_error(FakeAPIError(500, "internal")) == "transient"


def test_client_success():
    c, f = client(['{"action":"ACTION1"}'])
    assert c.complete("s", "u") == ('{"action":"ACTION1"}', "m1")
    assert c.calls == 1


def test_client_counts_tokens():
    fake = FakeClient([])
    def create(**kw):
        msg = SimpleNamespace(content="ok")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)], model="m1",
                               usage=SimpleNamespace(prompt_tokens=1200, completion_tokens=80))
    fake.chat.completions.create = create
    c = LLMClient(api_key="x", models=["m1"], min_interval=0, client=fake, sleep=lambda s: None)
    c.complete("s", "u"); c.complete("s", "u")
    assert (c.tokens_in, c.tokens_out) == (2400, 160)
    assert c.stats()["tokens_in"] == 2400


def test_client_rate_limit_then_ok():
    c, f = client([FakeAPIError(429, "PerMinute retry in 2s"), "ok"])
    assert c.complete("s", "u") == ("ok", "m1")
    assert c.errors["rate_limit"] == 1


def test_client_daily_quota_moves_to_next_model():
    c, f = client([FakeAPIError(429, "PerDay quota"), "ok"])
    assert c.complete("s", "u") == ("ok", "m2")
    assert c.dead == {"m1"}
    assert [m for m, _ in f.asked] == ["m1", "m2"]
    f.script.append("ok2")
    assert c.complete("s", "u") == ("ok2", "m2")        # m1 stays dropped


def test_client_bad_param_drops_reasoning():
    c, f = client([FakeAPIError(400, "reasoning_effort not supported"), "ok"])
    assert c.complete("s", "u") == ("ok", "m1")
    assert f.asked == [("m1", True), ("m1", False)]


def test_client_json_mode_dropped_if_rejected():
    fake = FakeClient([FakeAPIError(422, "Extra inputs are not permitted: response_format"), "ok"])
    c = LLMClient(api_key="x", models=["m1"], min_interval=0, client=fake,
                  sleep=lambda s: None, reasoning=None, json_mode=True)
    assert c.complete("s", "u") == ("ok", "m1")
    assert c.json_mode is False and c.errors["bad_param"] == 1


def test_presets_complete():
    from llm_agent import PROVIDERS, DEFAULT_PROVIDER
    assert DEFAULT_PROVIDER == "anthropic"
    assert PROVIDERS["anthropic"]["json_mode"] is False
    for name, p in PROVIDERS.items():
        assert {"base_url", "key_name", "models", "min_interval", "reasoning", "json_mode"} <= set(p), name


def test_client_fatal_stops():
    c, f = client([FakeAPIError(400, "API key not valid")])
    assert c.complete("s", "u") == (None, None)
    assert c.exhausted
    assert c.complete("s", "u") == (None, None)      # no further calls
    assert len(f.asked) == 1


def test_client_busy_model_tries_next_for_this_turn_only():
    c, f = client([FakeAPIError(503, "high demand")] * 2 + ["ok", "ok again"])
    assert c.complete("s", "u") == ("ok", "m2")          # m1 busy -> m2 answers
    assert not c.dead
    assert c.complete("s", "u") == ("ok again", "m1")    # next turn starts at m1 again


def test_client_all_busy_skips_turn_without_dropping():
    c, f = client([FakeAPIError(503, "high demand")] * 4 + ["ok"])
    assert c.complete("s", "u") == (None, None)
    assert not c.exhausted and not c.dead
    assert c.complete("s", "u") == ("ok", "m1")


def test_client_all_models_exhausted():
    c, f = client([FakeAPIError(429, "PerDay"), FakeAPIError(404, "not found")])
    assert c.complete("s", "u") == (None, None)
    assert c.exhausted


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
    print(f"all {len(tests)} tests passed")
