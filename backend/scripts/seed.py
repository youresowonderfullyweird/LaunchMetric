from pathlib import Path
from sqlalchemy import select
from app.db.session import factory
from app.models import Project
from app.api.router import save_project
from app.schemas.api import ProjectSave
from app.schemas import SimulationRequest
with factory()() as db:
    for path in sorted(Path('examples').glob('*.json')):
        if path.stem not in ('cloud_kitchen','saas','ev_charging'):continue
        request=SimulationRequest.model_validate_json(path.read_text());name=request.assumptions.business.name
        if db.scalar(select(Project).where(Project.name==name)) is None:save_project(ProjectSave(name=name,request=request),db)
