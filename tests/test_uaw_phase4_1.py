import asyncio
import io
import json
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from uaw.installer.inventory.database import InventoryDatabase
from uaw.orchestrator.core.orchestrator import Orchestrator
from uaw.orchestrator.discovery import RegistryDiscovery, RegistryDiscoveryError
from uaw.orchestrator.models import (AgentDescriptor, Capability, ExecutionRequest, ExecutionStatus,
                                     Task, TaskStatus, Workflow, WorkflowStatus)
from uaw.orchestrator.models.common import canonical_json
from uaw.orchestrator.planner import ConservativeProjectPlanner, TaskDecomposer, CapabilityExtractor
from uaw.orchestrator.runtime.execution_manager import ExecutionManager
from uaw.orchestrator.runtime.mock_runtime import MockRuntime
from uaw.orchestrator.security import DefaultDenyExecutionPolicy, PermissionManager
from uaw.orchestrator.state import SqliteWorkflowStore


def agent_record(**overrides):
    row = {"id": "uaw:agents:fixture:0123456789ab", "logical_id": "agents/fixture", "type": "agents", "name": "Fixture Agent", "description": "fixture", "category": "test", "version": None, "dependencies": [], "compatibility": {}, "security": {"status": "UNVERIFIED"}, "provenance": {}, "original_metadata": {}}
    row.update(overrides)
    return row


class ModelTests(unittest.TestCase):
    def test_task_capability_and_agent_validation(self):
        task = Task("wf:task:1", "wf", "Task", "Description")
        self.assertEqual(task.status, TaskStatus.PLANNED)
        with self.assertRaises(ValueError): Task("bad", "wf", "", "Description")
        with self.assertRaises(ValueError): Capability("cap", "Build", priority=101)
        descriptor = RegistryDiscovery([agent_record()]).discover()[0]
        self.assertEqual(descriptor.component_id, "uaw:agents:fixture:0123456789ab")
        self.assertIsNone(descriptor.capabilities)
        with self.assertRaises(ValueError): AgentDescriptor("", "l", "n", None, None, None, None, None, None, None, None, None, None, None)

    def test_serialization_is_deterministic(self):
        workflow = Workflow("wf", "Build a thing", [Task("wf:task:1", "wf", "Intake", "Build a thing")])
        self.assertEqual(canonical_json(workflow), canonical_json(workflow))
        self.assertIn('"status":"PLANNED"', canonical_json(workflow))

    def test_execution_request_validates_timeout(self):
        with self.assertRaises(ValueError): ExecutionRequest("e", "w", "t", "c", "mock", timeout=0)


class PlannerTests(unittest.TestCase):
    def test_safe_default_is_explicitly_request_intake_not_semantic_decomposition(self):
        workflow = ConservativeProjectPlanner().plan("wf", "Build a shop")
        self.assertEqual(len(workflow.tasks), 1)
        self.assertEqual(workflow.tasks[0].title, "Project request intake")
        self.assertIn("No semantic task decomposition provider is configured", workflow.planning_notes[0])

    def test_planner_provider_interfaces_accept_deterministic_fixture(self):
        class FixtureDecomposer(TaskDecomposer):
            provider_name = "test-fixture"
            def decompose(self, workflow_id, request): return [Task(workflow_id + ":t", workflow_id, "Fixture", request)]
        class FixtureCapabilities(CapabilityExtractor):
            def extract(self, task, request): return [Capability("test:read", "read")]
        plan = ConservativeProjectPlanner(FixtureDecomposer(), FixtureCapabilities()).plan("wf", "Inspect")
        self.assertEqual(plan.tasks[0].required_capabilities, ["read"])


class DiscoveryTests(unittest.TestCase):
    def test_registry_discovery_filters_agents_and_preserves_identities(self):
        records = [agent_record(), {"id": "skill", "type": "skills"}]
        found = RegistryDiscovery(records).discover()
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].logical_id, "agents/fixture")
        self.assertIsNone(found[0].trust_state)

    def test_empty_registry_and_missing_metadata_remain_explicit(self):
        self.assertEqual(RegistryDiscovery([]).discover(), [])
        found = RegistryDiscovery([agent_record()]).discover()[0]
        self.assertIsNone(found.capabilities)
        self.assertIsNone(found.supported_platforms)
        self.assertIsNone(found.required_skills)
        self.assertIsNone(found.version)

    def test_duplicate_agent_id_is_rejected(self):
        with self.assertRaises(RegistryDiscoveryError): RegistryDiscovery([agent_record(), agent_record()]).discover()


class RuntimeSecurityTests(unittest.TestCase):
    def setUp(self): self.request = ExecutionRequest("exec-1", "wf", "task", "component", "mock")

    def test_runtime_contract_and_mock_runtime(self):
        runtime = MockRuntime({"ok": True})
        async def exercise():
            self.assertTrue(await runtime.validate(self.request))
            await runtime.prepare(self.request)
            result = await runtime.execute(self.request)
            await runtime.terminate(self.request)
            return result
        result = asyncio.run(exercise())
        self.assertEqual(result.status, ExecutionStatus.COMPLETED)
        self.assertTrue(runtime.terminated)

    def test_default_execution_policy_denies_even_with_registered_mock(self):
        manager = ExecutionManager(runtimes={"mock": MockRuntime()})
        result = asyncio.run(manager.execute(self.request))
        self.assertEqual(result.status, ExecutionStatus.POLICY_BLOCKED)
        self.assertFalse(manager.runtimes["mock"].prepared)

    def test_authorization_cannot_override_default_policy_denial(self):
        policy = DefaultDenyExecutionPolicy()
        decision = policy.evaluate(self.request)
        with self.assertRaises(PermissionError): PermissionManager().authorize("exec-1", "operator", decision)

    def test_state_transitions_reject_skipping_policy_gate(self):
        manager = PermissionManager()
        self.assertEqual(manager.transition(ExecutionStatus.DISCOVERED, ExecutionStatus.SELECTED), ExecutionStatus.SELECTED)
        with self.assertRaises(ValueError): manager.transition(ExecutionStatus.SELECTED, ExecutionStatus.RUNNING)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.database = InventoryDatabase(Path(self.tmp.name) / "inventory.sqlite3")
        self.store = SqliteWorkflowStore(self.database)
    def tearDown(self): self.tmp.cleanup()

    def test_workflow_persistence_round_trip_and_update(self):
        workflow = Workflow("wf:1", "Inspect project", [Task("wf:1:t1", "wf:1", "Intake", "Inspect project")])
        self.store.save(workflow)
        loaded = self.store.load("wf:1")
        self.assertEqual(canonical_json(loaded), canonical_json(workflow))
        self.assertEqual(len(self.store.list()), 1)
        workflow.tasks[0].status = TaskStatus.AUTHORIZATION_REQUIRED
        self.store.save(workflow)
        self.assertEqual(self.store.load("wf:1").tasks[0].status, TaskStatus.AUTHORIZATION_REQUIRED)

    def test_inventory_database_honors_configured_database_path(self):
        expected = Path(self.tmp.name) / "configured.sqlite3"
        with patch.dict("os.environ", {"UAW_DATABASE_PATH": str(expected)}):
            self.assertEqual(InventoryDatabase().path, expected.resolve())

    def test_core_creates_workflow_discovers_but_does_not_select_or_execute(self):
        plan = Orchestrator([agent_record()], workflow_store=self.store).plan("Review this project")
        self.assertFalse(plan.selection_performed)
        self.assertFalse(plan.execution_performed)
        self.assertEqual(len(plan.discovered_agents), 1)
        self.assertEqual(self.store.load(plan.workflow.workflow_id).user_request, "Review this project")

    def test_cli_plan_is_explicit_about_unimplemented_selection_and_execution(self):
        from uaw.cli.main import main
        from uaw.config import DEFAULTS
        output = io.StringIO()
        with patch("uaw.cli.main.load_config", return_value=dict(DEFAULTS)), \
             patch("uaw.cli.main.RegistryAdapter.load", return_value=[agent_record()]), \
             patch("uaw.cli.main.InstallationRepository.default", return_value=type("Repo", (), {"database": self.database})()), \
             redirect_stdout(output):
            code = main(["--root", str(Path(self.tmp.name)), "orchestrator", "plan", "Inspect project", "--json"])
        result = json.loads(output.getvalue())
        self.assertEqual(code, 0)
        self.assertFalse(result["selection_performed"])
        self.assertFalse(result["execution_performed"])


if __name__ == "__main__": unittest.main()
