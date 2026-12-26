import json
import tempfile
import unittest
from pathlib import Path

from auditor.scanner import scan_repository
from auditor.validator import validate_all
from auditor.duplicate_detector import find_duplicates
from auditor.security_analyzer import analyze_security
from auditor.license_analyzer import analyze_licenses, nearest_ancestor_licenses
from auditor.catalogue_comparator import compare_catalogue
from auditor.integrity_checker import check_integrity
from auditor.report_generator import redact

class AuditorTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
 def tearDown(self): self.tmp.cleanup()
 def put(self,path,text):
  p=self.root/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding="utf-8"); return p
 def test_nested_skill_discovery_and_validation(self):
  self.put("skills/cat/nested/SKILL.md","---\nname: nested\ndescription: Useful skill\n---\nSee [guide](missing.md)\n")
  components=scan_repository(self.root)
  self.assertEqual(len(components),1); self.assertEqual(components[0]["type"],"skills")
  self.assertIn("BROKEN_REFERENCE",[f["code"] for x in validate_all(components,self.root) for f in x["findings"]])
 def test_invalid_yaml_and_missing_metadata(self):
  self.put("skills/x/SKILL.md","---\nname no-colon\n---\nbody\n")
  findings=validate_all(scan_repository(self.root),self.root)[0]["findings"]
  self.assertIn("SKILL_FRONTMATTER",[f["code"] for f in findings])
 def test_invalid_json_hook(self):
  self.put("hooks/test.json","{invalid")
  self.assertIn("INVALID_JSON",[f["code"] for x in validate_all(scan_repository(self.root),self.root) for f in x["findings"]])
 def test_marketplace_metadata_is_not_a_plugin(self):
  self.put("plugins/plugins/marketplace/.claude-plugin/marketplace.json",'{"name":"example-marketplace","plugins":[]}')
  self.assertEqual(scan_repository(self.root),[])
 def test_loop_keyword_in_supporting_doc_is_not_loop_component(self):
  self.put("skills/example/references/closed-loop.md","This reference discusses a loop.")
  self.assertEqual(scan_repository(self.root),[])
 def test_nested_embedded_agent_ids_retain_path_identity(self):
  self.put("plugins/plugins/collections/a/agents/reviewer.md","# Reviewer\nUseful description\n")
  self.put("plugins/plugins/collections/b/agents/reviewer.md","# Reviewer\nUseful description\n")
  rows=[x for x in scan_repository(self.root) if x["type"]=="agents"]
  self.assertEqual(len({x["id"] for x in rows}),2)
 def test_duplicate_detection_by_id_and_content(self):
  a={"id":"agents/x","type":"agents","name":"a","description":"","path":"a.md","primary_file":"a.md","files":["a.md"],"content_hash":"same"}
  b={**a,"path":"b.md","primary_file":"b.md","files":["b.md"]}
  self.assertTrue(any(x["strategy"]=="identical_primary_file" and x["evidence"]=="all_component_files_identical" for x in find_duplicates([a,b])))
 def test_duplicate_primary_file_does_not_claim_supporting_tree_match(self):
  a={"id":"skills/a","type":"skills","name":"a","description":"","path":"a","primary_file":"a/SKILL.md","files":["a/SKILL.md","a/ref.md"],"content_hash":"same"}
  b={**a,"id":"skills/b","name":"b","path":"b","primary_file":"b/SKILL.md","files":["b/SKILL.md","b/ref.md"]}
  group=next(x for x in find_duplicates([a,b]) if x["strategy"]=="identical_primary_file")
  self.assertEqual(group["evidence"],"primary_file_matches_supporting_tree_unverified")
  self.assertEqual(group["shared_supporting_paths"],["ref.md"])
 def test_similarity_results_are_repeatable(self):
  rows=[{"id":f"skills/cat/{i}","type":"skills","name":f"agent helper {i}","description":"A reusable automation workflow helper","content_hash":str(i),"files":[f"{i}/SKILL.md"],"primary_file":f"{i}/SKILL.md"} for i in range(30)]
  self.assertEqual(find_duplicates(rows),find_duplicates(rows))
 def test_security_redacts_secret_value(self):
  self.put("agents/agent.md",'name = "api_key"\nSECRET = "abcdefghijklmnopqrstuvwxyz123456"\nos.system("rm -rf /tmp")\n')
  findings=analyze_security(scan_repository(self.root),self.root)
  self.assertTrue(findings); self.assertNotIn("abcdefghijklmnopqrstuvwxyz123456",str(findings))
 def test_license_detection_unknown_is_not_mit(self):
  self.put("skills/x/SKILL.md","---\nname: x\ndescription: x\n---\n")
  self.assertEqual(analyze_licenses(scan_repository(self.root),self.root)[0]["status"],"unknown")
 def test_catalogue_comparison(self):
  rows=[{"id":"skills/a/x","type":"skills","name":"x","path":"x","description":""}]
  result=compare_catalogue(rows,{"generatedAt":"2026-01-01","counts":{"skills":1}},{"schemaVersion":"1.2.0","count":1,"components":[{"id":"skills/a/x","name":"x"}]})
  self.assertEqual(result["counts"]["unverifiable"],1)
  missing=compare_catalogue([],{"generatedAt":"2026-01-01"},{"count":1,"components":[{"id":"skills/a/x"}]})
  self.assertEqual(missing["counts"]["missing"],1)
 def test_integrity_detects_change(self):
  path=self.put("agents/a.md","before")
  row=scan_repository(self.root)[0]
  path.write_text("after",encoding="utf-8")
  self.assertEqual(check_integrity([row],self.root)[0]["status"],"changed")
 def test_declared_license_and_report_redaction(self):
  self.put("skills/x/SKILL.md","---\nname: x\ndescription: x\nlicense: Apache-2.0\n---\n")
  self.assertEqual(analyze_licenses(scan_repository(self.root),self.root)[0]["license"],"Apache-2.0")
  self.assertNotIn("verysecretvalue123",redact("api_key=verysecretvalue123"))
 def test_ancestor_license_is_reported_without_being_inherited(self):
  self.put("skills/LICENSE","Apache license text")
  self.put("skills/x/SKILL.md","---\nname: x\ndescription: x\n---\n")
  row=scan_repository(self.root)[0]
  self.assertEqual(nearest_ancestor_licenses(row,self.root),["skills/LICENSE"])
  self.assertEqual(analyze_licenses([row],self.root)[0]["status"],"unknown")
 def test_root_license_is_only_an_inheritance_candidate(self):
  self.put("LICENSE","Repository license text")
  self.put("skills/x/SKILL.md","---\nname: x\ndescription: x\n---\n")
  row=scan_repository(self.root)[0]
  self.assertEqual(nearest_ancestor_licenses(row,self.root),["LICENSE"])
  self.assertEqual(analyze_licenses([row],self.root)[0]["status"],"unknown")
 def test_named_license_files_are_detected(self):
  self.put("skills/x/LICENSE-original-author","Terms text")
  self.put("skills/x/SKILL.md","---\nname: x\ndescription: x\n---\n")
  row=scan_repository(self.root)[0]
  self.assertIn("skills/x/LICENSE-original-author",analyze_licenses([row],self.root)[0]["license_files"])
 def test_markdown_shell_examples_are_informational(self):
  self.put("agents/agent.md","# Agent\nThe command example uses os.system(\"rm -rf /tmp/demo\").\n")
  findings=analyze_security(scan_repository(self.root),self.root)
  self.assertTrue(findings)
  self.assertTrue(all(f["severity"]=="INFORMATIONAL" for f in findings))

if __name__=="__main__": unittest.main()
