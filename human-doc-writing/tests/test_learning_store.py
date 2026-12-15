"""用真实命令跨进程验证写法记录。个人库和稿件全部放在临时目录。"""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
STORE = SCRIPTS / "learning_store.py"
LINT = SCRIPTS / "lint_ai_style.py"


class LearningTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.user = self.root / "user"
        self.events = self.user / "学习记录" / "events.jsonl"
        self.env = dict(os.environ, HUMAN_DOC_USER_DIR=str(self.user), PYTHONDONTWRITEBYTECODE="1")

    def cli(self, script, *args, code=0):
        result = subprocess.run(
            [sys.executable, str(script), *args], env=self.env, cwd=self.root,
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, code, (args, result.stderr, result.stdout))
        return result.stdout if not code else result.stderr

    def command(self, *args, code=0):
        return json.loads(self.cli(STORE, *args, code=code))

    def propose(self, doc="A", *, kind="order", project="X", action="首行写去向",
                confirmed=False, pattern=None, code=0):
        args = ["propose", "--doc", doc, "--type", "prd", "--kind", kind,
                "--scope", "入口迁移", "--exclude", "新功能", "--action", action,
                "--reason", "便于核对"]
        if project:
            args.extend(["--project", project])
        if confirmed:
            args.append("--confirmed")
        if pattern is not None:
            args.extend(["--pattern", pattern])
        return self.command(*args, code=code)

    def pick(self, doc, project="X", type_id="prd"):
        args = ["--project", project] if project else []
        return self.command("pick", "--type", type_id, "--doc", doc, *args)

    def used(self, rid, doc, code=0):
        return self.command("used", "--id", rid, "--doc", doc, code=code)

    def feedback(self, rid, doc, result, code=0):
        return self.command("feedback", "--id", rid, "--doc", doc, "--result", result, code=code)

    def test_reads_do_not_create_storage(self):
        self.assertEqual(self.pick("A"), {"active": [], "trial": []})
        self.assertEqual(self.command("list"), [])
        self.assertEqual(self.command("recent"), [])
        self.assertFalse(self.user.exists())

    def test_repeated_corrections_and_original_draft_cannot_approve_a_trial(self):
        first = self.propose()
        self.assertEqual(first["status"], "trial")
        self.assertEqual(first["evidence_count"], 1)
        before = self.events.read_bytes()
        self.assertEqual(self.propose(), first)
        self.assertEqual(self.propose(), first)
        self.assertEqual(self.pick("A")["trial"], [])
        self.used(first["id"], "A", code=2)
        self.feedback(first["id"], "A", "approve", code=2)
        self.assertEqual(self.events.read_bytes(), before)
        self.assertEqual(len(self.command("list")), 1)

    def test_trial_is_spent_even_if_session_ends_then_delayed_approval_counts(self):
        rid = self.propose()["id"]
        trial, = self.pick("B")["trial"]
        self.assertEqual(trial["id"], rid)
        self.assertEqual(trial["exclude"], "新功能")
        self.assertEqual(self.used(rid, "B")["status"], "candidate")
        self.assertEqual(self.pick("C"), {"active": [], "trial": []})
        self.used(rid, "C", code=2)
        self.feedback(rid, "C", "approve", code=2)
        approved = self.feedback(rid, "B", "approve")
        self.assertEqual(approved["approval_count"], 1)
        self.assertEqual(approved["evidence_count"], 1)
        for doc in ("C", "D"):
            self.assertEqual(self.pick(doc)["active"][0]["id"], rid)

    def test_none_keeps_candidate_out_of_pick_and_does_not_demote_active(self):
        rid = self.propose()["id"]
        self.used(rid, "B")
        self.assertEqual(self.feedback(rid, "B", "none")["status"], "candidate")
        self.assertEqual(self.pick("C")["trial"], [])
        confirmed = self.propose(confirmed=True)
        self.assertEqual(confirmed["id"], rid)
        self.assertEqual(confirmed["evidence_count"], 1)
        self.assertEqual(confirmed["status"], "active")
        self.used(rid, "C")
        self.assertEqual(self.feedback(rid, "C", "none"), confirmed)

    def test_second_proposal_enables_trial_or_spent_candidate_without_approval(self):
        for spent in (False, True):
            with self.subTest(spent=spent):
                action = "列成表格" if spent else "调整顺序"
                rid = self.propose(action=action)["id"]
                if spent:
                    self.used(rid, "B")
                repeat = self.propose("C", action=action)
                self.assertEqual(repeat["id"], rid)
                self.assertEqual(repeat["status"], "active")
                self.assertEqual(repeat["evidence_count"], 2)
                self.assertEqual(repeat["approval_count"], 0)

    def test_changed_exclusion_requires_revocation_before_new_proposal(self):
        args = ("propose", "--kind", "order", "--project", "X", "--type", "prd",
                "--scope", "所有PRD", "--action", "首行写旧入口", "--reason", "便于核对")
        rid = self.command(*args, "--doc", "A", "--exclude", "纯文案")["id"]
        self.used(rid, "B")
        before = self.events.read_bytes()
        revised = (*args, "--doc", "B", "--exclude", "纯文案和新功能")
        error = self.command(*revised, code=2)
        self.assertEqual(error["error"], f"排除条件和已有写法 {rid} 不同：要改条件请先 revoke {rid}，再重新 propose")
        self.assertEqual(self.events.read_bytes(), before)
        self.assertEqual(self.pick("C"), {"active": [], "trial": []})
        old, = self.command("list")
        self.assertEqual((old["status"], old["evidence_count"], old["exclude"]), ("candidate", 1, "纯文案"))
        self.command("revoke", "--id", rid)
        self.assertNotEqual(self.command(*revised)["id"], rid)
        self.assertEqual(self.pick("C")["trial"][0]["exclude"], "纯文案和新功能")

    def test_explicit_confirmation_can_activate_trial_and_be_revoked_by_rejection(self):
        rid = self.propose()["id"]
        confirmed = self.propose(confirmed=True)
        self.assertEqual(confirmed["id"], rid)
        self.assertEqual(confirmed["status"], "active")
        self.assertEqual(confirmed["approval_count"], 0)
        self.feedback(rid, "B", "approve", code=2)
        self.assertEqual(self.feedback(rid, "B", "reject")["status"], "stopped")

    def test_all_trials_are_visible_but_only_one_can_be_used_per_draft(self):
        first = self.propose()["id"]
        second = self.propose(kind="presentation")["id"]
        self.assertNotEqual(first, second)
        self.assertEqual([r["id"] for r in self.pick("B")["trial"]], [first, second])
        self.used(second, "B")
        self.used(second, "B")
        self.feedback(second, "B", "approve")
        self.used(first, "B", code=2)
        for action in ("列出约束", "保留旧入口"):
            self.used(self.propose(action=action, confirmed=True)["id"], "B")
        self.assertEqual([r["id"] for r in self.pick("C")["trial"]], [first])

    def test_projects_and_types_are_separate_and_global_requires_confirmation(self):
        x = self.propose()["id"]
        y = self.propose(project="Y")["id"]
        self.assertNotEqual(x, y)
        self.assertEqual([r["id"] for r in self.pick("B", "Y")["trial"]], [y])
        self.assertEqual(self.pick("B", "X", "how-to")["trial"], [])
        self.assertEqual(self.pick("B", None)["trial"], [])
        self.assertIn("--confirmed", self.propose(project=None, code=2)["error"])
        shared = self.propose(project=None, confirmed=True)["id"]
        for project in ("X", "Y", None):
            self.assertEqual([r["id"] for r in self.pick("C", project)["active"]], [shared])
        self.assertEqual(self.pick("C", "X", "essay")["active"], [])

    def test_three_distinct_used_and_approved_drafts_make_rule_durable(self):
        rid = self.propose()["id"]
        for n, doc in enumerate(("B", "C", "D"), 1):
            self.used(rid, doc)
            result = self.feedback(rid, doc, "approve")
            self.assertEqual(self.feedback(rid, doc, "approve"), result)
            self.assertEqual(result["approval_count"], n)
            self.assertEqual(result["durable"], n == 3)
        self.assertTrue(self.pick("E")["active"][0]["durable"])
        self.used(rid, "E")
        self.assertEqual(self.feedback(rid, "E", "reject")["status"], "stopped")
        self.assertEqual(self.pick("F")["active"], [])

    def test_reject_stops_trial(self):
        rid = self.propose()["id"]
        self.used(rid, "B")
        self.assertEqual(self.feedback(rid, "B", "reject")["status"], "stopped")
        self.assertEqual(self.pick("C"), {"active": [], "trial": []})

    def test_revoke_is_local_and_old_approval_cannot_revive_old_or_new_id(self):
        rid = self.propose()["id"]
        other = self.propose(action="保留标题", confirmed=True)["id"]
        self.used(rid, "B")
        self.feedback(rid, "B", "approve")
        before = self.events.read_bytes()
        self.command("revoke", "--id", rid, "--reason", "恢复默认")
        self.assertTrue(self.events.read_bytes().startswith(before))
        self.assertEqual([r["id"] for r in self.pick("C")["active"]], [other])
        new = self.propose("D")
        self.assertNotEqual(new["id"], rid)
        self.assertEqual(new["approval_count"], 0)
        self.assertEqual(self.feedback(rid, "B", "approve")["status"], "stopped")
        # 模拟已经落盘的旧认可再次出现在日志尾部。
        with self.events.open("ab") as handle:
            handle.write(before.splitlines(keepends=True)[-1])
        self.assertEqual([r["id"] for r in self.pick("E")["trial"]], [new["id"]])
        self.assertEqual([r["id"] for r in self.pick("E")["active"]], [other])
        self.assertEqual(self.command("list", "--status", "stopped", "--type", "prd")[0]["id"], rid)

    def test_recent_counts_status_changes_and_respects_days(self):
        rid = self.propose()["id"]
        row = json.loads(self.events.read_text(encoding="utf-8"))
        row["at"] = "2001-01-01T00:00:00+00:00"
        self.events.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.used(rid, "B")
        self.feedback(rid, "B", "approve")
        self.command("revoke", "--id", rid, "--reason", "不再沿用")
        changes = self.command("recent", "--days", "1")
        self.assertEqual([c["status"] for c in changes], ["stopped", "active", "candidate"])
        self.assertEqual(changes[0]["revoke_reason"], "不再沿用")

    def test_confirm_streak_is_by_distinct_doc_type_and_project(self):
        group = ("--type", "prd", "--project", "X")

        def log(doc, clean, *scope):
            return self.command("outcome", "--doc", doc, "--clean", clean, *(scope or group))

        self.assertEqual(self.command("skip-confirm", *group), {"streak": 0, "skip": False})
        log("A", "yes")
        log("B", "yes")
        self.assertEqual(log("B", "yes"), {"streak": 2, "skip": False})
        log("Z", "no", "--type", "prd", "--project", "Y")
        log("W", "no", "--type", "essay", "--project", "X")
        log("C", "yes")
        self.assertEqual(self.command("skip-confirm", *group), {"streak": 3, "skip": True})
        self.assertEqual(self.command("skip-confirm", "--type", "prd")["streak"], 0)
        self.assertEqual(log("B", "no"), {"streak": 1, "skip": False})
        self.assertEqual(log("D", "no"), {"streak": 0, "skip": False})

    def test_pattern_must_be_valid_and_only_for_wording(self):
        self.propose(kind="wording", pattern="(", code=2)
        self.propose(kind="order", pattern="蓝莓", code=2)
        self.propose(kind="wording", pattern=" ", code=2)
        self.propose(kind="other", code=2)
        self.assertFalse(self.events.exists())

    def lint(self, text, *args, code=0):
        path = self.root / "draft.md"
        path.write_text(text, encoding="utf-8")
        return self.cli(LINT, str(path), "--strict", *args, code=code)

    def test_lint_only_warns_for_selected_active_wording_in_prose(self):
        text = "海盐星球转了一圈。\n\n`砂糖星球`"
        baseline = self.lint(text)
        one = self.propose(kind="wording", action="去掉海盐星球", pattern="海盐星[球系]", confirmed=True)["id"]
        two = self.propose(kind="wording", action="去掉砂糖星球", pattern="砂糖星球", confirmed=True)["id"]
        self.propose(kind="wording", project="Y", action="其他项目禁用", pattern="海盐", confirmed=True)
        no_pattern = self.propose(kind="wording", confirmed=True)["id"]
        self.assertEqual(self.lint(text), baseline)
        self.assertEqual(self.lint(text, "--learned", f"{two},{no_pattern}"), baseline)
        result = self.lint(text, "--learned", f"{one},{two}")
        self.assertIn(f"[个人写法 {one}] 1 处，第 1 行", result)
        self.assertNotIn(two, result)
        self.assertNotIn("其他项目禁用", result)
        self.assertIn("阻断项=0", result)
        self.lint(text + "\n<!-- source: 过程备注 -->", "--learned", one, code=1)
        self.command("revoke", "--id", one)
        result = self.lint(text, "--learned", one)
        self.assertNotIn(f"[个人写法 {one}]", result)
        self.assertIn("已跳过", result)

    def test_lint_skips_both_unregistered_trials_with_or_without_doc(self):
        text = "蓝莓星球和海盐星球。"
        ids = [self.propose(kind="wording", action=f"不用{word}", pattern=word)["id"]
               for word in ("蓝莓星球", "海盐星球")]
        args = ("--learned", ",".join(ids))
        for doc in (("--doc", "Z"), ()):
            with self.subTest(doc=doc):
                result = self.lint(text, *args, *doc)
                self.assertNotIn("[个人写法 ", result)
                for rid in ids:
                    self.assertIn(f"{rid} 未启用，也没在这篇稿登记使用，已跳过", result)
        self.used(ids[0], "Z")
        result = self.lint(text, *args, "--doc", "Z")
        self.assertIn(f"[个人写法 {ids[0]}]", result)
        self.assertNotIn(f"[个人写法 {ids[1]}]", result)
        self.assertIn(f"{ids[1]} 未启用，也没在这篇稿登记使用，已跳过", result)

    def test_lint_only_checks_a_registered_trial_on_its_draft_until_rejected(self):
        text = "蓝莓星球正绕行。"
        rid = self.propose(kind="wording", action="去掉蓝莓星球", pattern="蓝莓星球")["id"]
        args = ("--learned", rid)
        hit = f"[个人写法 {rid}]"
        self.used(rid, "B")
        self.assertIn(hit, self.lint(text, *args, "--doc", "B"))
        self.assertNotIn(hit, self.lint(text, *args, "--doc", "C"))
        self.assertNotIn(hit, self.lint(text, *args))
        self.feedback(rid, "B", "reject")
        self.assertNotIn(hit, self.lint(text, *args, "--doc", "B"))


if __name__ == "__main__":
    unittest.main()
