from skills_registry import SkillRecord, GetSkillRequest, get_skill
r=get_skill(GetSkillRequest("csv.parse"),[SkillRecord("example.parser","1.0.0",("csv.parse",),"example","sha256:"+"a"*64)])
assert r.authority_effect=="NONE"
print(r.status.value,r.selected.skill_id)
