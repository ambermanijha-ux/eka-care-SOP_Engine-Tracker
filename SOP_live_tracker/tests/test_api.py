"""API flow with the LLM switched off (no network). Uses a temporary data directory."""
import os
import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME), str(HOME / "sop_engine")]

_tmp = tempfile.mkdtemp(prefix="sop_tracker_test_")
os.environ.update({"SOP_TRACKER_DATA_DIR": _tmp, "SOP_TRACKER_LLM": "0", "SOP_TRACKER_CODE_PROCS": "2", "SOP_TRACKER_API_KEY": "test-key",
                   "SOP_TRACKER_ENV_FILE": str(Path(_tmp) / "none.env")})

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from service.app import app  # noqa: E402

H = {"Authorization": "Bearer test-key"}
GU = "uh patient નો report normal છે . પછી sugar check કરાવ્યું, huh બસ. Rameshભાઈ એ  medicine લીધી."


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_info(client):
    assert client.get("/healthz").json() == {"ok": True}
    i = client.get("/v1/info").json()
    assert i["llm_enabled"] is False and i["auth_required"] is True and i["languages"] == ["gu", "te"]


def test_auth_required(client):
    assert client.post("/v1/check", json={"text": GU}).status_code == 401
    assert client.post("/v1/check", json={"text": GU}, headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.post("/v1/check", json={"text": GU}, headers={"X-API-Key": "test-key"}).status_code == 200


def test_check_then_decide(client):
    r = client.post("/v1/check", json={"text": GU, "chunk_id": "CH-T1", "annotator_id": "a1", "round": "rework_1"},
                    headers=H)
    assert r.status_code == 200
    c = r.json()
    assert c["status"] == "complete" and c["tier"] == "code" and c["llm"]["status"] == "disabled"
    assert c["language"] == "gu" and c["language_detected"] is True and c["original_text"] == GU
    fixes = [x for x in c["issues"] if x["kind"] == "fix"]
    assert fixes and c["corrected_text"] != GU
    # accept every fix -> the engine's corrected text
    d = client.post(f"/v1/checks/{c['check_id']}/decisions", headers=H,
                    json={"decisions": {x["id"]: "accepted" for x in fixes}}).json()
    assert d["final_text"] == c["corrected_text"] and not d["hand_edited"] and not d["unknown_issue_ids"]
    # re-deciding replaces the earlier decisions; reject all -> original text
    d2 = client.post(f"/v1/checks/{c['check_id']}/decisions", headers=H,
                     json={"decisions": {x["id"]: "rejected" for x in fixes}}).json()
    assert d2["final_text"] == GU
    g = client.get(f"/v1/checks/{c['check_id']}", headers=H).json()
    assert g["final_text"] == GU and g["decisions"]["decisions"]
    s = client.get("/v1/stats", headers=H).json()
    assert s["checks"] >= 1 and s["checks_decided"] >= 1 and any(r["rejected"] for r in s["by_rule"])
    assert client.get("/v1/checks", params={"chunk_id": "CH-T1"}, headers=H).json()["checks"][0]["chunk_id"] == "CH-T1"


def test_hand_edit_and_unknown_ids(client):
    c = client.post("/v1/check", json={"text": GU, "language": "gu"}, headers=H).json()
    d = client.post(f"/v1/checks/{c['check_id']}/decisions", headers=H,
                    json={"decisions": {"nope": "accepted"}, "final_text": "hand typed"}).json()
    assert d["final_text"] == "hand typed" and d["hand_edited"] and d["unknown_issue_ids"] == ["nope"]


def test_unsupported_language_and_empty_text(client):
    c = client.post("/v1/check", json={"text": "मरीज़ ठीक है", "language": "hi"}, headers=H).json()
    assert c["supported"] is False and c["issues"] == [] and c["status"] == "complete"
    c = client.post("/v1/check", json={"text": "  ", "language": "gu"}, headers=H).json()
    assert c["issues"] == []


def test_prefetch_without_llm(client):
    r = client.post("/v1/prefetch", json={"text": GU}, headers=H)
    assert r.status_code == 202 and r.json()["queued"] is False


def test_limits_and_404(client):
    assert client.get("/v1/checks/chk_missing", headers=H).status_code == 404
    assert client.post("/v1/check", json={"text": "x" * 20001}, headers=H).status_code == 413


def test_ui_served(client):
    r = client.get("/ui")
    assert r.status_code == 200 and "reference review panel" in r.text
