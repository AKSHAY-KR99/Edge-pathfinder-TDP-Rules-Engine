from typing import Dict

from exception.rule_error import RulesErrorCode, RulesErrorMessage
from exception.rules_exception import RulesException, CustomException
from infrastructure.sql.pathfinder.tables import VirtusaProjects
from app import app

import pytz
from datetime import datetime
from sqlalchemy.orm import scoped_session


class VirtusaProjectManagement:

    def __init__(self, db_session, elastic):
        self.db_session = scoped_session(db_session)

    def upsert_project_manager_id(self, data):
        project_exists = self.db_session.query(VirtusaProjects).filter(
            VirtusaProjects.project_id == data['project_id']
        ).first()
        project_manager_custom: VirtusaProjects = VirtusaProjects(
            project_id=data['project_id'],
            project_manager_id=data['project_manager_id']
        )
        if project_exists is None:
            self.db_session.add(project_manager_custom)
        else:
            project_manager_custom.id = project_exists.id
            self.db_session.merge(project_manager_custom)
        self.db_session.commit()

        project_manager_details: VirtusaProjects = self.db_session.query(VirtusaProjects).filter(
            VirtusaProjects.project_id == data['project_id']
        ).first()

        if project_manager_details is None:
            raise RulesException(
                RulesErrorMessage.PROJECT_UPDATE_FAILED_SQL,
                RulesErrorCode.PROJECT_UPDATE_FAILED_SQL
            )

    def update_project_manager_id(self, data):
        project_exists = self.db_session.query(VirtusaProjects).filter(
            VirtusaProjects.project_id == data['project_id']
        ).first()
        project_manager_custom: VirtusaProjects = VirtusaProjects(
            project_id=data['project_id'],
            project_manager_id=data['project_manager_id']
        )
        if project_exists is None:
            self.db_session.add(project_manager_custom)
        else:
            project_manager_custom.id = project_exists.id
            self.db_session.merge(project_manager_custom)
        self.db_session.commit()

        project_manager_details: VirtusaProjects = self.db_session.query(VirtusaProjects).filter(
            VirtusaProjects.project_id == data['project_id']
        ).first()

        if project_manager_details is None:
            raise RulesException(
                RulesErrorMessage.PROJECT_UPDATE_FAILED_SQL,
                RulesErrorCode.PROJECT_UPDATE_FAILED_SQL
            )
