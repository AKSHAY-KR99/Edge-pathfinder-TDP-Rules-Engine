from typing import Dict

from data_management.base_controllers.job_management import JobManagement
from exception.rule_error import RulesErrorCode, RulesErrorMessage
from exception.rules_exception import RulesException, CustomException
from infrastructure.sql.pathfinder.hcl_tables import JobCustom
from elasticsearch7 import ElasticsearchException
from app import app

import pytz
from datetime import datetime
from sqlalchemy.orm import scoped_session

class HCLJobManagement(JobManagement):

    def __init__(self, db_session, elastic):
        self.db_session = scoped_session(db_session)
        self.elastic = elastic
        self.candidate_index = elastic.get('candidate_index')
        self.application_index = elastic.get('application_index')
        self.job_index = elastic.get('job_index')

    def update_elastic(self, index: str, body: any, _id: str, error_message: RulesErrorMessage, code: RulesErrorCode):
        try:
            self.elastic['obj'].index(index=index, body=body, id=_id, refresh=True)
        except ElasticsearchException as ex:
            raise RulesException(error_message, code)

    def get_elastic(self, index: str, _id: str, error_message: RulesErrorMessage, code: RulesErrorCode):
        try:
            return self.elastic['obj'].get(index=index, id=_id)
        except ElasticsearchException as e:
            raise RulesException(error_message, code)

    def upsert_job(self, data):
        job_exists = self.db_session.query(JobCustom).filter(
            JobCustom.job_id == data['job_id']
        ).first()
        job_custom: JobCustom = JobCustom(
            job_id=data['job_id'],
            job_flag=data.get('job_flag', 'NA'),
            job_allocation_percent=data.get("job_allocation_percent", 0),
            constructs=data.get("constructs", [{}]),
            resource_manager_ids=data.get("resource_manager_ids"),
            tpg_manager_ids = data.get("tpg_manager_ids"),
            admin_ids = data.get("admin_ids"),
            l0_code=data.get("l0_code", None),
            l1_code=data.get("l1_code", None),
            l2_code=data.get("l2_code", None),
            l3_code=data.get("l3_code", None),
            cwl_code=data.get("cwl_code", None),
            cwl_description=data.get("cwl_description", None)
        )
        if job_exists is None:
            self.db_session.add(job_custom)
        else:
            job_custom.id = job_exists.id #str(job_exists.id)
            self.db_session.merge(job_custom)
        self.db_session.commit()

        job_details: JobCustom = self.db_session.query(JobCustom).filter(
            JobCustom.job_id == data['job_id']
        ).first()

        if job_details is None:
            raise RulesException(
                RulesErrorMessage.JOB_UPDATE_FAILED_SQL,
                RulesErrorCode.JOB_UPDATE_FAILED_SQL
            )

        job_id = data['job_id']
        existing_data = self.get_elastic(
            self.job_index, job_id,
            RulesErrorMessage.JOB_NOT_FOUND_ELASTIC,
            RulesErrorCode.JOB_NOT_FOUND_ELASTIC
        )

        existing_data['_source']['resource_manager_ids'] = job_details.resource_manager_ids
        existing_data['_source']['tpg_manager_ids'] = job_details.tpg_manager_ids
        existing_data['_source']['admin_ids'] = job_details.admin_ids
        existing_data['_source']['l0_code'] = job_details.l0_code
        existing_data['_source']['l1_code'] = job_details.l1_code
        existing_data['_source']['l2_code'] = job_details.l2_code
        existing_data['_source']['l3_code'] = job_details.l3_code
        existing_data['_source']['cwl_code'] = job_details.cwl_code
        existing_data['_source']['cwl_description'] = job_details.cwl_description

        self.update_elastic(
            self.job_index, existing_data['_source'], job_id,
            RulesErrorMessage.JOB_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.JOB_UPDATE_FAILED_ELASTIC
        )



