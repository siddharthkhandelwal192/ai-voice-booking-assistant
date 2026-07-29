from scripts.repository_guard import ROOT, history_findings, privacy_findings, secret_findings


def test_no_known_secret_format_in_public_files():
    assert secret_findings() == []


def test_only_synthetic_personal_data_and_urls_are_present():
    assert privacy_findings() == []


def test_fresh_history_has_no_secret_or_local_path():
    assert history_findings() == []


def test_publication_approval_preserves_confidentiality_boundaries():
    checklist = (ROOT / "PUBLICATION_APPROVAL_CHECKLIST.md").read_text(encoding="utf-8")
    assert "APPROVED FOR PUBLIC PORTFOLIO RELEASE" in checklist
    assert "Publishing or relicensing the private internal repository" in checklist
    assert "Exposing production credentials" in checklist
    assert "Exposing customer" in checklist
    assert "Exposing private infrastructure" in checklist
    assert "Publishing real call transcripts" in checklist
    assert "NOT APPROVED FOR PUBLICATION" not in checklist


def test_environment_template_contains_no_values_for_provider_keys():
    env = (ROOT / ".env.example").read_text(encoding="utf-8")
    for name in (
        "LLM_API_KEY",
        "VOICE_PROVIDER_API_KEY",
        "BOOKING_PROVIDER_API_KEY",
        "CRM_PROVIDER_API_KEY",
    ):
        assert f"{name}=\n" in env


def test_no_runtime_or_customer_export_is_tracked():
    forbidden_suffixes = {".db", ".sqlite", ".rdb", ".wav", ".mp3", ".mp4"}
    assert not [
        path
        for path in ROOT.rglob("*")
        if path.is_file() and ".git" not in path.parts and path.suffix.lower() in forbidden_suffixes
    ]
