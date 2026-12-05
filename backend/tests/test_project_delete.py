from unittest.mock import Mock
from uuid import uuid4
import importlib
import pytest
from fastapi import HTTPException
router = importlib.import_module('app.api.router')

def test_delete_owned_project(monkeypatch):
    collection = Mock()
    doc = collection.document.return_value
    doc.get.return_value.exists = True
    scoped = Mock(return_value=collection)
    monkeypatch.setattr(router, 'projects_for', scoped)
    project_id = uuid4()
    assert router.delete_project(project_id, 'owner').status_code == 204
    scoped.assert_called_once_with('owner')
    collection.document.assert_called_once_with(str(project_id))
    doc.delete.assert_called_once_with()

def test_missing_or_other_users_project(monkeypatch):
    collection = Mock()
    doc = collection.document.return_value
    doc.get.return_value.exists = False
    scoped = Mock(return_value=collection)
    monkeypatch.setattr(router, 'projects_for', scoped)
    with pytest.raises(HTTPException) as exc:
        router.delete_project(uuid4(), 'other-user')
    assert exc.value.status_code == 404
    scoped.assert_called_once_with('other-user')
    doc.delete.assert_not_called()

def test_get_project_is_scoped_to_authenticated_owner(monkeypatch):
    from app.schemas.api import ProjectDetail
    from uuid import uuid4
    project_id = uuid4()
    from app.ai.fallback import fallback_assumptions
    from app.schemas.api import AnalyzeRequest
    from app.schemas import SimulationRequest
    request = SimulationRequest(assumptions=fallback_assumptions(AnalyzeRequest(idea='Test startup idea', location='Chennai', budget=100000, type='Service')))
    detail = ProjectDetail(id=project_id, name='Owned', created_at='2026-01-01T00:00:00Z', request=request, result={}, recommendations=[])
    collection = Mock()
    doc = collection.document.return_value
    doc.get.return_value.exists = True
    doc.get.return_value.get.return_value = detail.model_dump_json()
    scoped = Mock(return_value=collection)
    monkeypatch.setattr(router, 'projects_for', scoped)
    result = router.get_project(project_id, 'owner-uid')
    assert result.id == project_id
    scoped.assert_called_once_with('owner-uid')
    collection.document.assert_called_once_with(str(project_id))
