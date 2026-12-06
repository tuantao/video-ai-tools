from gemini_full_video_editor import api_keys


def test_label_masks_key():
    key = api_keys.ApiKey("gemini", "Free", "AIzaSyDUMMYKEY1234")
    assert key.label() == "Free (…1234)"
    assert "DUMMYKEY" not in key.label()


def test_is_quota_error():
    assert api_keys.is_quota_error(RuntimeError("429 RESOURCE_EXHAUSTED"))
    assert not api_keys.is_quota_error(RuntimeError("invalid api key"))


def test_env_keys_are_loaded_but_never_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(api_keys, "STORE_PATH", tmp_path / "api_keys.json")
    monkeypatch.setenv("GEMINI_API_KEYS", "envkey-one-1111, envkey-two-2222")
    loaded = api_keys.keys_for("gemini")
    assert [k.key for k in loaded] == ["envkey-one-1111", "envkey-two-2222"]
    api_keys.ensure_key("gemini", "envkey-one-1111", "typed again")
    assert not (tmp_path / "api_keys.json").exists()
