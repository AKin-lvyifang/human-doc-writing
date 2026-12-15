#!/usr/bin/env python3
"""按时间顺序重放个人写法和确认卡记录，命令结果以 JSON 输出。"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path


KINDS = ("order", "presentation", "wording")
STATUSES = ("candidate", "trial", "active", "stopped")
IDENTITY = ("type", "project", "kind", "scope", "action")


def event_path() -> Path:
    root = os.environ.get("HUMAN_DOC_USER_DIR")
    user = Path(root).expanduser() if root else Path(__file__).resolve().parents[1] / "user"
    return user / "学习记录" / "events.jsonl"


@dataclass
class Rule:
    info: dict
    origin: str
    status: str = "trial"
    proposed: set[str] = field(default_factory=set)
    used: set[str] = field(default_factory=set)
    approved: set[str] = field(default_factory=set)

    def summary(self) -> dict:
        return {
            "id": self.info["id"],
            "status": self.status,
            "evidence_count": len(self.proposed),
            "approval_count": len(self.approved),
            "durable": self.status == "active" and len(self.approved) >= 3,
        }

    def details(self) -> dict:
        return {**self.info, **self.summary()}


class Store:
    def __init__(self):
        self.path = event_path()
        self.rules: dict[str, Rule] = {}
        self.tried_docs: set[str] = set()
        self.outcomes: dict[tuple[str, str], dict[str, bool]] = {}
        self.changes: list[dict] = []
        if self.path.is_file():
            with self.path.open(encoding="utf-8") as handle:
                for line in handle:
                    self.apply(json.loads(line))

    def apply(self, event: dict) -> bool:
        """新操作和重放共用同一套判断。返回 False 表示没有变化。"""
        op = event["op"]
        doc = event.get("doc")
        if op == "outcome":
            group = self.outcomes.setdefault((event["type"], event["project"]), {})
            if group.get(doc) == event["clean"]:
                return False
            # 同一稿件更正结果时保留它原来的顺序。
            group[doc] = event["clean"]
            return True

        rid = event["id"]
        rule = self.rules.get(rid)
        before = rule.status if rule else None
        if rule is None:
            if op != "propose":
                raise ValueError(f"找不到写法 {rid}")
            rule = self.rules[rid] = Rule({"id": rid, **event["info"]}, doc)
        if rule.status == "stopped":
            if op == "used" and doc not in rule.used:
                raise ValueError(f"{rid} 已停用，不能再使用")
            return False

        if op == "propose":
            if doc in rule.proposed and not (event["confirmed"] and rule.status != "active"):
                return False
            rule.proposed.add(doc)
            if event["confirmed"] or len(rule.proposed) > 1:
                rule.status = "active"
        elif op == "used":
            if doc in rule.used:
                return False
            if rule.status == "trial":
                if doc == rule.origin:
                    raise ValueError("提出写法的原稿不能试用")
                if doc in self.tried_docs:
                    raise ValueError("同一篇稿最多试用一条写法")
                self.tried_docs.add(doc)
                rule.status = "candidate"
            elif rule.status != "active":
                raise ValueError("这条写法已经试过，等原试用稿的反馈")
            rule.used.add(doc)
        elif op == "feedback":
            result = event["result"]
            if doc not in rule.used and (result == "approve" or rule.status != "active"):
                raise ValueError("这篇稿没有登记使用该写法，请核对 used 记录")
            if result == "approve":
                if doc in rule.approved:
                    return False
                rule.approved.add(doc)
                rule.status = "active"
            elif result == "reject":
                rule.status = "stopped"
            # none 不代表认可或否定，试用机会已在 used 时消耗。
        elif op == "revoke":
            rule.status = "stopped"
        else:
            raise ValueError(f"未知操作 {op}")

        if rule.status != before:
            change = {"at": event["at"], "op": op, **rule.details()}
            if doc:
                change["doc"] = doc
            if op == "revoke" and event.get("reason"):
                change["revoke_reason"] = event["reason"]
            self.changes.append(change)
        return True

    def record(self, op: str, **fields) -> None:
        event = {"at": datetime.now(timezone.utc).isoformat(), "op": op, **fields}
        if self.apply(event):
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(event, ensure_ascii=False) + "\n")

    def propose(self, args: argparse.Namespace) -> dict:
        info = {name: getattr(args, name) for name in (*IDENTITY, "exclude", "reason")}
        if args.pattern is not None:
            if args.kind != "wording":
                raise ValueError("只有 wording 可以指定 --pattern")
            if not args.pattern.strip():
                raise ValueError("正则表达式不能为空")
            try:
                re.compile(args.pattern)
            except (re.error, OverflowError) as exc:
                raise ValueError(f"正则表达式无效：{exc}") from exc
            info["pattern"] = args.pattern
        for rid, rule in self.rules.items():
            if rule.status != "stopped" and all(rule.info[k] == info[k] for k in IDENTITY):
                if rule.info["exclude"] != info["exclude"]:
                    raise ValueError(f"排除条件和已有写法 {rid} 不同：要改条件请先 revoke {rid}，再重新 propose")
                self.record("propose", id=rid, doc=args.doc, confirmed=args.confirmed)
                return rule.summary()

        if not args.project and not args.confirmed:
            raise ValueError("请指定 --project。创建跨项目写法需要本人明确确认并加 --confirmed")
        rid = f"r-{len(self.rules) + 1:04d}"
        self.record("propose", id=rid, doc=args.doc, confirmed=args.confirmed, info=info)
        return self.rules[rid].summary()

    def pick(self, args: argparse.Namespace) -> dict:
        result = {"active": [], "trial": []}
        for rule in self.rules.values():
            if rule.status not in result or rule.origin == args.doc:
                continue
            if rule.info["type"] != args.type or rule.info["project"] not in ("", args.project):
                continue
            result[rule.status].append(rule.details())
        return result

    def skip_confirm(self, args: argparse.Namespace) -> dict:
        group = self.outcomes.get((args.type, args.project), {})
        streak = 0
        for clean in reversed(group.values()):
            if not clean:
                break
            streak += 1
        return {"streak": streak, "skip": streak >= 3}

    def run(self, args: argparse.Namespace):
        op = args.command
        if op == "propose":
            return self.propose(args)
        if op == "pick":
            return self.pick(args)
        if op == "list":
            return [
                rule.details() for rule in self.rules.values()
                if (not args.status or rule.status == args.status)
                and (not args.type or rule.info["type"] == args.type)
            ]
        if op == "recent":
            if args.days < 1:
                raise ValueError("--days 须为正整数")
            start = datetime.now(timezone.utc) - timedelta(days=args.days)
            return [c for c in reversed(self.changes) if datetime.fromisoformat(c["at"]) >= start]
        if op == "outcome":
            self.record(op, doc=args.doc, type=args.type, project=args.project, clean=args.clean == "yes")
        if op in ("outcome", "skip-confirm"):
            return self.skip_confirm(args)

        fields = {k: v for k, v in vars(args).items() if k != "command"}
        self.record(op, **fields)
        return self.rules[args.id].summary()


def learned_wording(ids: list[str], doc: str | None = None) -> tuple[list[dict], list[str]]:
    """只检查已启用或本稿登记试用的措辞，同时返回跳过的原因。"""
    store = Store()
    selected = []
    notices = []
    for rid in dict.fromkeys(ids):
        rule = store.rules.get(rid)
        if not rule or (rule.status != "active" and doc not in rule.used):
            notices.append(f"{rid} 未启用，也没在这篇稿登记使用，已跳过")
        elif rule.status == "stopped":
            notices.append(f"{rid} 已停用，已跳过")
        elif rule.info["kind"] == "wording" and rule.info.get("pattern"):
            selected.append(rule.info)
    return selected, notices


def nonempty(value: str) -> str:
    if not value.strip():
        raise argparse.ArgumentTypeError("请填写非空内容")
    return value.strip()


def doc_id(value: str) -> str:
    value = nonempty(value)
    if re.search(r"[\s/\\:]", value):
        raise argparse.ArgumentTypeError("请用匿名稿件编号，不要提供路径、链接或原文")
    return value


class CommandParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def build_parser() -> argparse.ArgumentParser:
    parser = CommandParser(description="记录和查询个人写法与确认卡结果，输出 JSON。")
    sub = parser.add_subparsers(dest="command", required=True, title="可用命令")
    propose = sub.add_parser("propose", help="提出一条写法，同一写法在另一篇稿再次提出即启用")
    pick = sub.add_parser("pick", help="取适用项目和文体的已启用与待试列表，自行核对适用条件")
    used = sub.add_parser("used", help="登记实际使用，试用机会立即消耗，同一篇稿最多试一条")
    feedback = sub.add_parser("feedback", help="认可本稿用过的写法，或否定试过、已启用的写法")
    revoke = sub.add_parser("revoke", help="停用指定写法，保留其余写法")
    recent = sub.add_parser("recent", help="按时间倒序查看近期的写法变化")
    listing = sub.add_parser("list", help="按状态或文体查看写法")
    outcome = sub.add_parser("outcome", help="登记一篇稿的确认卡是否原样通过")
    skip = sub.add_parser("skip-confirm", help="查看连续原样通过的篇数，满 3 篇跳过确认卡")

    for cmd in (propose, pick, outcome, skip):
        cmd.add_argument("--type", required=True, type=nonempty, help="文体编号，如 prd")
        cmd.add_argument("--project", default="", type=str.strip, help="项目代号，留空表示无项目限制的写法或无项目的确认卡")
    for cmd in (propose, pick, used, feedback, outcome):
        cmd.add_argument("--doc", required=True, type=doc_id, help="匿名稿件编号，如 d-01，同稿所有版本共用一个编号")
    for cmd in (used, feedback, revoke):
        cmd.add_argument("--id", required=True, type=nonempty, help="写法编号，如 r-0001")

    propose.add_argument("--kind", required=True, choices=KINDS, help="顺序调整 order、呈现切换 presentation、禁用措辞 wording")
    propose.add_argument("--scope", required=True, type=nonempty, help="适用条件")
    propose.add_argument("--exclude", required=True, type=nonempty, help="不适用的情形。修改前先用 revoke 撤回原写法")
    propose.add_argument("--action", required=True, type=nonempty, help="要采用的具体写法")
    propose.add_argument("--reason", required=True, type=nonempty, help="采用这条写法的理由")
    propose.add_argument("--pattern", help="仅 wording 可填，匹配禁用措辞的 Python 正则表达式")
    propose.add_argument("--confirmed", action="store_true", help="本人已明确确认，直接启用。新建通用写法时必填")
    feedback.add_argument("--result", required=True, choices=("approve", "reject", "none"),
                          help="认可 approve、否定 reject、未表态 none")
    revoke.add_argument("--reason", type=nonempty, help="停用原因")
    recent.add_argument("--days", type=int, default=30, help="查看最近几天的变化，默认 30 天")
    listing.add_argument("--status", choices=STATUSES, help="候选 candidate、待试 trial、启用 active、停用 stopped")
    listing.add_argument("--type", type=nonempty, help="只列出指定文体编号的写法")
    outcome.add_argument("--clean", required=True, choices=("yes", "no"), help="确认卡原样通过填 yes，改过或未确认填 no")
    return parser


def main() -> int:
    try:
        args = build_parser().parse_args()
        result = Store().run(args)
    except (OSError, ValueError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
