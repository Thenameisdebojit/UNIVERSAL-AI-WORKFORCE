from abc import ABC, abstractmethod
import json
from uaw.installer.inventory.database import InventoryDatabase, utc_now
from uaw.orchestrator.models import Task, Workflow, WorkflowStatus, TaskStatus
from uaw.orchestrator.models.common import canonical_json
from uaw.orchestrator.exceptions import WorkflowNotFound


class WorkflowStore(ABC):
    @abstractmethod
    def save(self, workflow: Workflow) -> None: ...
    @abstractmethod
    def load(self, workflow_id: str) -> Workflow: ...
    @abstractmethod
    def list(self) -> list[Workflow]: ...


def workflow_from_dict(data):
    tasks = []
    for row in data.get("tasks", []):
        row = dict(row); row["status"] = TaskStatus(row.get("status", "PLANNED")); tasks.append(Task(**row))
    return Workflow(workflow_id=data["workflow_id"], user_request=data["user_request"], tasks=tasks, status=WorkflowStatus(data.get("status", "PLANNED")), execution_history=data.get("execution_history", []), created_at=data.get("created_at"), updated_at=data.get("updated_at"), planning_notes=data.get("planning_notes", []))


class SqliteWorkflowStore(WorkflowStore):
    def __init__(self, database: InventoryDatabase): self.database = database
    def save(self, workflow):
        payload = canonical_json(workflow)
        with self.database.transaction() as conn:
            conn.execute("INSERT INTO workflow_states(workflow_id,workflow_status,created_at,updated_at,payload_json) VALUES(?,?,?,?,?) ON CONFLICT(workflow_id) DO UPDATE SET workflow_status=excluded.workflow_status,updated_at=excluded.updated_at,payload_json=excluded.payload_json", (workflow.workflow_id, workflow.status.value, workflow.created_at, workflow.updated_at, payload))
    def load(self, workflow_id):
        with self.database.connection() as conn: row = conn.execute("SELECT payload_json FROM workflow_states WHERE workflow_id=?", (workflow_id,)).fetchone()
        if not row: raise WorkflowNotFound(workflow_id)
        return workflow_from_dict(json.loads(row["payload_json"]))
    def list(self):
        with self.database.connection() as conn: rows = conn.execute("SELECT payload_json FROM workflow_states ORDER BY created_at,workflow_id").fetchall()
        return [workflow_from_dict(json.loads(row["payload_json"])) for row in rows]
