import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from skills_registry.get_skill import GetSkillRequest, GetSkillStatus, SkillRecord, get_skill

DIGEST = "sha256:" + "a" * 64

def skill(*, loaded=False, skill_id="ai.parser", provides=("ai.output.parse",)):
    return SkillRecord(skill_id, "1.0.0", provides, "valo-skills-registry", DIGEST, loaded=loaded)

def test_have_when_loaded():
    r = get_skill(GetSkillRequest("ai.output.parse", "m1"), [skill(loaded=True)])
    assert r.status is GetSkillStatus.HAVE
    assert r.selected.skill_id == "ai.parser"
    assert r.authority_effect == "NONE"

def test_available_when_admitted_not_loaded():
    r = get_skill(GetSkillRequest("ai.output.typed"), [skill(provides=("ai.output.typed",))])
    assert r.status is GetSkillStatus.AVAILABLE

def test_candidates_are_deterministic():
    r = get_skill(GetSkillRequest("x"), [
        skill(skill_id="z.skill", provides=("x",)),
        skill(skill_id="a.skill", provides=("x",)),
    ])
    assert r.status is GetSkillStatus.CANDIDATES
    assert [x.skill_id for x in r.candidates] == ["a.skill", "z.skill"]

def test_gap_is_explicit_and_hands_off_without_authority():
    r = get_skill(GetSkillRequest("missing.capability", "m2"), [])
    assert r.status is GetSkillStatus.GAP
    assert r.capability_scout_request() == {
        "kind": "CapabilityGap", "need": "missing.capability", "mission_id": "m2",
        "constraints": (), "authorityEffect": "NONE"
    }

def test_unadmitted_external_candidate_is_not_available():
    external = SkillRecord("external.skill", "1.0.0", ("x",), "github:upstream@sha", DIGEST, admitted=False)
    assert get_skill(GetSkillRequest("x"), [external]).status is GetSkillStatus.GAP

def test_authority_creation_rejected():
    import pytest
    with pytest.raises(ValueError, match="SKILL_AUTHORITY_EFFECT_FORBIDDEN"):
        SkillRecord("bad.skill", "1.0.0", ("x",), "source", DIGEST, authority_effect="ALLOW")

def test_missing_provenance_fails_closed():
    import pytest
    with pytest.raises(ValueError, match="SKILL_PROVENANCE_INCOMPLETE"):
        SkillRecord("bad.skill", "1.0.0", ("x",), "", DIGEST)

def test_no_silent_capability_broadening():
    r = get_skill(GetSkillRequest("ai.output"), [skill(provides=("ai.output.parse",))])
    assert r.status is GetSkillStatus.GAP

def test_constraints_are_not_discarded():
    r=get_skill(GetSkillRequest("ai.output.parse", "m", ("offline",)), [skill(loaded=True)])
    assert r.status is GetSkillStatus.GAP
    assert r.capability_scout_request()["constraints"] == ("offline",)

def test_nonhex_digest_rejected():
    import pytest
    with pytest.raises(ValueError):
        SkillRecord("x","1.0.0",("x",),"example","sha256:"+"z"*64)
