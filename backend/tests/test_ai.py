import json
from types import SimpleNamespace

import pytest

from app.services import gemini

def valid_soundtrack():
    return {
        "songs": [
            {
                "title": f"Song {i}",
                "artist": f"Artist {i}",
                "reason": f"This song matches the atmosphere of the book."
            }
            for i in range(10)
        ],
        "overall_explanation": (
            "This soundtrack reflects the emotional journey of the book."
        )
    }

class FakeClient:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.closed = False
        self.interactions = SimpleNamespace(
            create=self.create
        )

    def create(self, **kwargs):
        self.kwargs = kwargs

        if self.error:
            raise self.error

        return self.response

    def close(self):
        self.closed = True


def test_generate_soundtrack_success(monkeypatch):
    payload = valid_soundtrack()
    fake_client = FakeClient(
        response=SimpleNamespace(
            output_text=json.dumps(payload)
        )
    )

    monkeypatch.setattr(gemini, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        gemini.genai,
        "Client",
        lambda **kwargs: fake_client
    )

    result = gemini.generate_soundtrack(
        "The Midnight Library",
        "Matt Haig",
        "dreamy",
        70
    )

    assert len(result.songs) == 10
    assert result.songs[0].title == "Song 0"
    assert result.overall_explanation
    assert fake_client.closed is True


def test_generate_soundtrack_rejects_empty_response(monkeypatch):
    fake_client = FakeClient(
        response=SimpleNamespace(output_text="")
    )

    monkeypatch.setattr(gemini, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        gemini.genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(ValueError, match="empty response"):
        gemini.generate_soundtrack(
            "Dune", "Frank Herbert", "mysterious", 80
        )

    assert fake_client.closed is True


def test_generate_soundtrack_rejects_invalid_json(monkeypatch):
    fake_client = FakeClient(
        response=SimpleNamespace(output_text="not valid JSON")
    )

    monkeypatch.setattr(gemini, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        gemini.genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(ValueError):
        gemini.generate_soundtrack(
            "Dune", "Frank Herbert", "mysterious", 80
        )

    assert fake_client.closed is True


def test_generate_soundtrack_rejects_duplicate_songs(monkeypatch):
    payload = valid_soundtrack()
    payload["songs"][1]["title"] = payload["songs"][0]["title"]
    payload["songs"][1]["artist"] = payload["songs"][0]["artist"]

    fake_client = FakeClient(
        response=SimpleNamespace(
            output_text=json.dumps(payload)
        )
    )

    monkeypatch.setattr(gemini, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        gemini.genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(ValueError, match="duplicate songs"):
        gemini.generate_soundtrack(
            "Dune", "Frank Herbert", "mysterious", 80
        )

    assert fake_client.closed is True


def test_generate_soundtrack_handles_api_failure(monkeypatch):
    fake_client = FakeClient(
        error=RuntimeError("Gemini service unavailable")
    )

    monkeypatch.setattr(gemini, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        gemini.genai,
        "Client",
        lambda **kwargs: fake_client
    )

    with pytest.raises(RuntimeError, match="Gemini service unavailable"):
        gemini.generate_soundtrack(
            "Dune", "Frank Herbert", "mysterious", 80
        )

    assert fake_client.closed is True


def test_generate_soundtrack_requires_api_key(monkeypatch):
    def unexpected_client_call(**kwargs):
        pytest.fail("Gemini client should not be created without an API key")

    monkeypatch.setattr(gemini, "GEMINI_API_KEY", None)
    monkeypatch.setattr(
        gemini.genai,
        "Client",
        unexpected_client_call
    )

    with pytest.raises(RuntimeError, match="GEMINI_API_KEY is missing"):
        gemini.generate_soundtrack(
            "Dune", "Frank Herbert", "mysterious", 80
        )