class OrchestratorError(RuntimeError): pass
class ModelValidationError(ValueError): pass
class WorkflowNotFound(OrchestratorError): pass
class ExecutionDenied(OrchestratorError): pass
