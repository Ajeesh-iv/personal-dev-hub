"""Unit tests for Personal Dev Hub workspace tools and orchestrator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import hub
from scripts import daily_orchestrator, journal_sync, knowledge_sync, readme_builder


class PersonalHubTests(unittest.TestCase):
    def test_slots_cover_at_least_ten_daily_contributions(self) -> None:
        self.assertGreaterEqual(len(daily_orchestrator.SLOTS), 10)
        names = [name for name, _, _ in daily_orchestrator.SLOTS]
        self.assertEqual(len(names), len(set(names)))

    def test_journal_and_task_lifecycle_in_temp_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with (
                mock.patch.object(journal_sync, "JOURNAL_DIR", tmp_path / "journal"),
                mock.patch.object(journal_sync, "TASKS_DIR", tmp_path / "tasks"),
                mock.patch.object(journal_sync, "BACKLOG_JSON", tmp_path / "tasks" / "backlog.json"),
                mock.patch.object(journal_sync, "TODO_MD", tmp_path / "tasks" / "TODO.md"),
            ):
                note_path = journal_sync.add_note("Verified async retry logic", tag="python")
                self.assertTrue(note_path.exists())
                self.assertIn("Verified async retry logic", note_path.read_text(encoding="utf-8"))

                task = journal_sync.add_task("Ship v1 dashboard", priority="high")
                self.assertEqual(task["status"], "open")
                self.assertTrue(journal_sync.complete_task(task["id"]))
                data = json.loads((tmp_path / "tasks" / "backlog.json").read_text(encoding="utf-8"))
                matched = [t for t in data["tasks"] if t["id"] == task["id"]]
                self.assertEqual(matched[0]["status"], "done")

    def test_knowledge_sync_helpers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            snippets = tmp_path / "snippets"
            snippets.mkdir(parents=True, exist_ok=True)
            (snippets / "sample.py").write_text("print('ok')\n", encoding="utf-8")

            with (
                mock.patch.object(knowledge_sync, "PROMPTS_DIR", tmp_path / "prompts"),
                mock.patch.object(knowledge_sync, "KATAS_DIR", tmp_path / "katas"),
                mock.patch.object(knowledge_sync, "SNIPPETS_DIR", snippets),
            ):
                p_msg = knowledge_sync.sync_prompt_vault()
                k_msg = knowledge_sync.sync_daily_kata()
                s_msg = knowledge_sync.sync_snippet_spotlight()
                self.assertIn("spotlight", p_msg.lower())
                self.assertIn("kata", k_msg.lower())
                self.assertIn("sample.py", s_msg)
                self.assertTrue((tmp_path / "prompts" / "README.md").exists())
                self.assertTrue((tmp_path / "katas" / "daily-kata.md").exists())
                self.assertTrue((snippets / "SPOTLIGHT.md").exists())

    def test_orchestrator_catchup_runs_without_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            slot_state = tmp_path / "slot-state.json"
            fake_slots = [
                (f"slot_{i:02d}", f"msg {i}", lambda idx=i: f"ok {idx}")
                for i in range(1, 13)
            ]
            with (
                mock.patch.object(daily_orchestrator, "SLOT_STATE_PATH", slot_state),
                mock.patch.object(daily_orchestrator, "SLOTS", fake_slots),
                mock.patch.object(daily_orchestrator, "SLOT_MAP", {n: (m, f) for n, m, f in fake_slots}),
                mock.patch.object(daily_orchestrator, "ROOT_DIR", tmp_path),
            ):
                out = daily_orchestrator.run_orchestrator("catchup", None, do_commit=False, target=10)
                self.assertGreaterEqual(len(out), 10)
                state = json.loads(slot_state.read_text(encoding="utf-8"))
                day_vals = list(state["days"].values())[0]
                self.assertGreaterEqual(len(day_vals["completed"]), 10)


if __name__ == "__main__":
    unittest.main()
