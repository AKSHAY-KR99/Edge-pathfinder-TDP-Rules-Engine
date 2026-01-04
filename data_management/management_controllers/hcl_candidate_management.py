import ast
from typing import Dict

from data_management.base_controllers.candidate_management import CandidateManagement
from exception.rule_error import RulesErrorCode, RulesErrorMessage
from exception.rules_exception import RulesException, CustomException
from infrastructure.sql.pathfinder.tables import CandidateProjectsCustom, CandidateCDPstatus, \
    CandidateApplicationCustom, JobCustom
from infrastructure.sql.pathfinder.hcl_tables import CandidateCustom
from infrastructure.sql.pathfinder.hcl_tables import ProjectMasterCustom
from infrastructure.sql.pathfinder.hcl_tables import CandidateCustom
from elasticsearch7 import ElasticsearchException
from app import app

import pytz
from datetime import datetime
from sqlalchemy.orm import scoped_session

class HCLCandidateManagement(CandidateManagement):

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

    def upsert_candidate(self, data):

        candidate_exists = self.db_session.query(CandidateCustom).filter(
            CandidateCustom.candidate_id == data['candidate_id']
        ).first()
        if candidate_exists is None:
            candidate_custom: CandidateCustom = CandidateCustom(
                candidate_id=data['candidate_id'],
                deployment_status=data['deployment_status'],
                cwl=data["current_working_location"],
                l0_code=data.get("l0_code", None),
                l1_code=data.get("l1_code", None),
                l2_code=data.get("l2_code", None),
                l3_code=data.get("l3_code", None),
                cwl_code=data.get("cwl_code", None),
                cwl_description=data.get("cwl_description", None),
                cdp_mask=data.get("cdp_mask", False)
            )
            self.db_session.add(candidate_custom)
        else:
            candidate_custom: CandidateCustom = CandidateCustom(
                id=str(candidate_exists.id),
                candidate_id=data['candidate_id'],
                deployment_status=data['deployment_status'],
                cwl=data["current_working_location"],
                l0_code=data.get("l0_code", None),
                l1_code=data.get("l1_code", None),
                l2_code=data.get("l2_code", None),
                l3_code=data.get("l3_code", None),
                cwl_code=data.get("cwl_code", None),
                cwl_description=data.get("cwl_description", None),
                cdp_mask=data.get("cdp_mask", False)
            )
            self.db_session.merge(candidate_custom)
        self.db_session.commit()

        candidate_details: CandidateCustom = self.db_session.query(CandidateCustom).filter(
            CandidateCustom.candidate_id == data['candidate_id']
        ).first()

        if candidate_details is None:
            raise RulesException(
                RulesErrorMessage.CANDIDATE_UPDATE_FAILED_SQL,
                RulesErrorCode.CANDIDATE_UPDATE_FAILED_SQL
            )

        candidate_id = data['candidate_id']
        existing_data = self.get_elastic(
            self.candidate_index, candidate_id,
            RulesErrorMessage.CANDIDATE_NOT_FOUND_ELASTIC,
            RulesErrorCode.CANDIDATE_NOT_FOUND_ELASTIC
        )

        existing_data['_source']['deployment_status'] = candidate_details.deployment_status
        existing_data['_source']['cwl'] = candidate_details.cwl
        existing_data['_source']['l0_code'] = candidate_details.l0_code
        existing_data['_source']['l1_code'] = candidate_details.l1_code
        existing_data['_source']['l2_code'] = candidate_details.l2_code
        existing_data['_source']['l3_code'] = candidate_details.l3_code

        existing_data['_source']['cwl_code'] = candidate_details.cwl_code
        existing_data['_source']['cwl_description'] = candidate_details.cwl_description
        existing_data['_source']['cdp_mask'] = candidate_details.cdp_mask

        self.update_elastic(
            self.candidate_index, existing_data['_source'], candidate_id,
            RulesErrorMessage.CANDIDATE_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_UPDATE_FAILED_ELASTIC
        )

    def upsert_candidate_project(self, data, candidate_partial_update=False) -> None:
        """
        Upsert Candidate Project.

        :param data: Candidate Data.
        :return: None
        :raise: RulesException
        """
        candidate_project_exists = self.db_session.query(CandidateProjectsCustom).filter(
            CandidateProjectsCustom.candidate_id == data['candidate_id'],
            CandidateProjectsCustom.project_id == data['project_id']
        ).first()
        if candidate_project_exists is None:
            candidate_project_custom = CandidateProjectsCustom(
                candidate_id=data['candidate_id'],
                project_id=data['project_id'],
                billing_status=data['billing_status']
            )
            self.db_session.add(candidate_project_custom)
        else:
            candidate_project_custom = CandidateProjectsCustom(
                id=str(candidate_project_exists.id),
                candidate_id=data['candidate_id'],
                project_id=data['project_id'],
                billing_status=data['billing_status']
            )
            self.db_session.merge(candidate_project_custom)
        self.db_session.commit()

        candidate_project_details = self.db_session.query(CandidateProjectsCustom).filter(
            CandidateProjectsCustom.candidate_id == data['candidate_id'],
            CandidateProjectsCustom.project_id == data['project_id']
        ).first()

        if candidate_project_details is None:
            raise RulesException(RulesErrorMessage.CANDIDATE_PROJECT_UPDATE_FAILED_SQL,
                                 RulesErrorCode.CANDIDATE_PROJECT_UPDATE_FAILED_SQL)

        candidate_id = data['candidate_id']

        existing_data = self.get_elastic(
            self.candidate_index, candidate_id,
            RulesErrorMessage.CANDIDATE_NOT_FOUND_ELASTIC,
            RulesErrorCode.CANDIDATE_NOT_FOUND_ELASTIC
        )

        if 'project_candidate' not in existing_data['_source'].keys():
            raise RulesException(RulesErrorMessage.CANDIDATE_PROJECT_NOT_FOUND_ELASTIC,
                                 RulesErrorCode.CANDIDATE_PROJECT_NOT_FOUND_ELASTIC)

        project_candidate_list = existing_data['_source']['project_candidate']
        for project in project_candidate_list:
            if project['project_id'] == candidate_project_details.project_id:
                project['billing_status'] = CandidateProjectsCustom.billing_status
            else:
                project_details = {'project_id': candidate_project_details.project_id,
                                   'billing_status': candidate_project_details.billing_status}
                project_candidate_list.append(project_details)

        existing_data['_source']['project_candidate'] = project_candidate_list

        self.update_elastic(
            self.candidate_index, existing_data['_source'], candidate_id,
            RulesErrorMessage.CANDIDATE_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_UPDATE_FAILED_ELASTIC
        )

    def update_candidate_project(self, data):
        pass

    def upsert_candidate_allocation(self, data):
        pass

    def delete_candidate_project(self, data):
        pass

    def upsert_candidate_cdp_status(self, data):
        candidate_cdp_status_exists = self.db_session.query(CandidateCDPstatus).filter(
            CandidateCDPstatus.candidate_id == data['candidate_id']
        ).first()
        if candidate_cdp_status_exists is None:
            candidate_cdp = CandidateCDPstatus(candidate_id=data['candidate_id'],
                                               role_id=data['finalized_role'],
                                               cdp_status=data['cdp_stats'])
            self.db_session.add(candidate_cdp)
        else:
            candidate_cdp = CandidateCDPstatus(
                id=str(candidate_cdp_status_exists.id),
                candidate_id=data['candidate_id'],
                role_id=data['finalized_role'],
                cdp_status=data['cdp_stats']
            )
            self.db_session.merge(candidate_cdp)
        self.db_session.commit()

        candidate_cdp_status = self.db_session.query(CandidateCDPstatus).filter(
            CandidateCDPstatus.candidate_id == data['candidate_id']
        ).first()

        if candidate_cdp_status is None:
            raise RulesException(RulesErrorMessage.CANDIDATE_CDP_STATUS_UPDATE_FAILED_SQL,
                                 RulesErrorCode.CANDIDATE_CDP_STATUS_UPDATE_FAILED_SQL)

        candidate_id = data['candidate_id']
        existing_data = self.get_elastic(
            self.candidate_index, candidate_id,
            RulesErrorMessage.CANDIDATE_NOT_FOUND_ELASTIC,
            RulesErrorCode.CANDIDATE_NOT_FOUND_ELASTIC
        )

        existing_data['_source']['cdp_status'] = candidate_cdp_status.cdp_status

        self.update_elastic(
            self.candidate_index, existing_data['_source'], candidate_id,
            RulesErrorMessage.CANDIDATE_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_UPDATE_FAILED_ELASTIC
        )

    def upsert_candidate_application_status(self, data):
        upsert_candidate_application_status = self.db_session.query(CandidateApplicationCustom).filter(
            CandidateApplicationCustom.candidate_id == data['candidate_id'],
            CandidateApplicationCustom.job_id == data['job_id']
        ).first()
        if upsert_candidate_application_status is None:
            candidate_app = CandidateApplicationCustom(
                candidate_id=data['candidate_id'],
                job_id=data['job_id'],
                release_date=data['release_date'],
                rejected_date=data['rejected_date'],
                rejected=data['rejected'],
                application_status=data['application_status'],
                iwo_status=None,
                reason=data['reason'],
                additional_comment=data['additional_comment'],
                applied_on=datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S')
            )
            self.db_session.add(candidate_app)

        elif upsert_candidate_application_status.application_status in ['withdraw', 'approved'] and data['application_status']=='approval_pending':
            candidate_app = CandidateApplicationCustom(
                candidate_id=data['candidate_id'],
                job_id=data['job_id'],
                release_date=data['release_date'],
                rejected_date=data['rejected_date'],
                rejected=data['rejected'],
                application_status=data['application_status'],
                iwo_status=None,
                reason=data['reason'],
                additional_comment=data['additional_comment'],
                applied_on=datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S')
            )
            candidate_app.id = upsert_candidate_application_status.id
            self.db_session.merge(candidate_app)

        elif upsert_candidate_application_status.application_status=='approval_pending' and data['application_status']=='rejected':
            candidate_app = CandidateApplicationCustom(
                candidate_id=data['candidate_id'],
                job_id=data['job_id'],
                release_date=data['release_date'],
                rejected_date=data['rejected_date'],
                rejected=data['rejected'],
                application_status=data['application_status'],
                iwo_status=None,
                reason=data['reason'],
                additional_comment=data['additional_comment'],
                applied_on=upsert_candidate_application_status.applied_on
            )
            candidate_app.id = upsert_candidate_application_status.id
            self.db_session.merge(candidate_app)

        else:
            candidate_app = CandidateApplicationCustom(
                candidate_id=data['candidate_id'],
                job_id=data['job_id'],
                release_date=data['release_date'],
                rejected_date=data['rejected_date'],
                rejected=data['rejected'],
                application_status=data['application_status'],
                iwo_status=upsert_candidate_application_status.iwo_status,
                reason=upsert_candidate_application_status.reason,
                additional_comment=upsert_candidate_application_status.additional_comment,
                applied_on=upsert_candidate_application_status.applied_on
            )
            candidate_app.id = upsert_candidate_application_status.id
            self.db_session.merge(candidate_app)
        self.db_session.commit()

        candidate_app_status = self.db_session.query(CandidateApplicationCustom).filter(
            CandidateApplicationCustom.candidate_id == data['candidate_id'],
            CandidateApplicationCustom.job_id == data['job_id']
        ).first()

        if candidate_app_status is None:
            raise RulesException(RulesErrorMessage.CANDIDATE_APPLICATION_UPDATE_FAILED_SQL,
                                 RulesErrorCode.CANDIDATE_APPLICATION_UPDATE_FAILED_SQL)

        try:
            unique_id = str(candidate_app_status.id)
            existing_data = self.get_elastic(
                self.application_index, unique_id,
                RulesErrorMessage.CANDIDATE_APPLICATION_NOT_FOUND_ELASTIC,
                RulesErrorCode.CANDIDATE_APPLICATION_NOT_FOUND_ELASTIC
            )
        except RulesException as err:
            existing_data = []

        payload = {
            'id': candidate_app_status.id,
            'candidate_id': candidate_app_status.candidate_id,
            'job_id': candidate_app_status.job_id,
            'release_date': candidate_app_status.release_date,
            'rejected_date': candidate_app_status.rejected_date,
            'rejected': candidate_app_status.rejected,
            'application_status': candidate_app_status.application_status,
            'iwo_status': candidate_app_status.iwo_status
        }

        if not existing_data:
            unique_id = candidate_app_status.id
        else:
            unique_id = existing_data['_source']['id']

        self.update_elastic(
            self.application_index, payload, str(unique_id),
            RulesErrorMessage.CANDIDATE_APPLICATION_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_APPLICATION_UPDATE_FAILED_ELASTIC
        )

    # noinspection PyMethodMayBeStatic
    def _prepare_data_for_application(self, data: Dict) -> Dict:
        return_payload = {
            'candidate_id': data['candidate_id'].strip(),
            'job_id': data['job_id'].strip(),
            'release_date': None,
            'rejected_date': None,
            'rejection_reason': None,
            'application_status': None,
            'additional_comment': None,
            'iwo_status': None
        }
        if data.get('release_date', False):
            return_payload['release_date'] = data['release_date']
        if data.get('rejected_date', False):
            return_payload['rejected_date'] = data['rejected_date']
        if data.get('rejection_reason', None) is not None:
            try:
                rejection_reas = ast.literal_eval(data['rejection_reason'])
                if rejection_reas.get('context', None):
                    rejection_reason = 'Rejection Reason:' + rejection_reas.get('context', '') + ' - ' + rejection_reas.get('cause', '')
                    additional_comment = rejection_reas.get('comment', None)
            except:
                rejection_reason = data['rejection_reason']
                additional_comment = None
            return_payload['rejection_reason'] = rejection_reason
            return_payload['additional_comment'] = additional_comment
        if data.get('application_status', False):
            return_payload['application_status'] = data['application_status']
        if data.get('iwo_status', False):
            return_payload['iwo_status'] = data['iwo_status']

        return return_payload

    def upsert_application(self, payload: Dict, in_iwo=True):
        """
        It will upsert application status which we get through data pipeline from IWO.

        :param payload: request payload
        :return:
        """
        data = self._prepare_data_for_application(payload)
        application = self.db_session.query(CandidateApplicationCustom).filter(
            CandidateApplicationCustom.candidate_id == data['candidate_id'],
            CandidateApplicationCustom.job_id == data['job_id']
        ).first()
        if application is None:
            candidate_app = CandidateApplicationCustom(
                candidate_id=data['candidate_id'],
                job_id=data['job_id'],
                release_date=data['release_date'],
                rejected_date=data['rejected_date'],
                rejected=None,
                reason=data['rejection_reason'],
                application_status=None,
                additional_comment=data['additional_comment'],
                iwo_status=data['iwo_status']
            )
            self.db_session.add(candidate_app)
        else:
            candidate_app = CandidateApplicationCustom(
                candidate_id=application.candidate_id,
                job_id=application.job_id,
                release_date=application.release_date,
                rejected_date=application.rejected_date,
                rejected=application.rejected,
                application_status=application.application_status,
                reason=data['rejection_reason'],
                additional_comment=data['additional_comment'],
                iwo_status=data['iwo_status']
            )
            candidate_app.id = application.id
            self.db_session.merge(candidate_app)
        self.db_session.commit()

        candidate_app_status = self.db_session.query(CandidateApplicationCustom).filter(
            CandidateApplicationCustom.candidate_id == data['candidate_id'],
            CandidateApplicationCustom.job_id == data['job_id']
        ).first()

        if candidate_app_status is None:
            raise RulesException(RulesErrorMessage.CANDIDATE_APPLICATION_UPDATE_FAILED_SQL,
                                 RulesErrorCode.CANDIDATE_APPLICATION_UPDATE_FAILED_SQL)

        try:
            unique_id = candidate_app_status.id
            existing_data = self.get_elastic(
                self.application_index, unique_id,
                RulesErrorMessage.CANDIDATE_APPLICATION_NOT_FOUND_ELASTIC,
                RulesErrorCode.CANDIDATE_APPLICATION_NOT_FOUND_ELASTIC
            )
        except RulesException as err:
            print(err.code, err.messages)
            existing_data = []

        payload = {
            'id': candidate_app_status.id,
            'candidate_id': candidate_app_status.candidate_id,
            'job_id': candidate_app_status.job_id,
            'release_date': candidate_app_status.release_date,
            'rejected_date': candidate_app_status.rejected_date,
            'rejected': candidate_app_status.rejected,
            'application_status': candidate_app_status.application_status,
            'iwo_status': candidate_app_status.iwo_status
        }

        if not existing_data:
            unique_id = candidate_app_status.id
        else:
            unique_id = existing_data['_source']['id']

        self.update_elastic(
            self.application_index, payload, str(unique_id),
            RulesErrorMessage.CANDIDATE_APPLICATION_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_APPLICATION_UPDATE_FAILED_ELASTIC
        )

    def upsert_job_grade(self, payload: Dict):
        """
        It will upsert Job Grade range.

        :param payload: request payload
        :return:
        """
        job_exists = self.db_session.query(JobCustom).filter(
            JobCustom.job_id == payload['job_id'],
        ).first()
        if job_exists is None:
            custom_job = JobCustom(
                job_id=payload['job_id'], low_grade=payload['low_band'], high_grade=payload['high_band'],
                low_subgrade=None, high_subgrade=None)
            self.db_session.add(custom_job)
        else:
            custom_job = JobCustom(
                job_id=payload['job_id'], low_grade=payload['low_band'], high_grade=payload['high_band'],
                low_subgrade=job_exists.low_subgrade, high_subgrade=job_exists.high_subgrade)
            custom_job.id = job_exists.id
            self.db_session.merge(custom_job)
        self.db_session.commit()

        custom_job_sql = self.db_session.query(JobCustom).filter(
            JobCustom.job_id == payload['job_id']
        ).first()
        if custom_job_sql is None:
            raise RulesException(RulesErrorMessage.JOB_GRADE_UPDATE_FAILED_SQL,
                                 RulesErrorCode.JOB_GRADE_UPDATE_FAILED_SQL)

        # Elastic job operations
        existing_job = self.get_elastic(
            self.job_index, payload['job_id'],
            RulesErrorMessage.JOB_NOT_FOUND_ELASTIC,
            RulesErrorCode.JOB_NOT_FOUND_ELASTIC
        )

        existing_job['_source']['grade_range'] = {
            "low_grade": custom_job_sql.low_grade,
            "high_grade": custom_job_sql.high_grade
        }

        self.update_elastic(
            self.job_index, existing_job['_source'], payload['job_id'],
            RulesErrorMessage.JOB_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.JOB_UPDATE_FAILED_ELASTIC
        )

    def upsert_job_sub_grade(self, payload: Dict):
        """
        It will upsert Job Sub Grade range.

        :param payload: request payload
        :return:
        """
        job_exists = self.db_session.query(JobCustom).filter(
            JobCustom.job_id == payload['job_id'],
        ).first()
        if job_exists is None:
            candidate_app = JobCustom(
                job_id=payload['job_id'], low_grade=None, high_grade=None,
                low_subgrade=payload['low_subband'], high_subgrade=payload['high_subband'])
            self.db_session.add(candidate_app)
        else:
            custom_job = JobCustom(
                job_id=payload['job_id'], low_grade=job_exists.low_grade, high_grade=job_exists.high_grade,
                low_subgrade=payload['low_subband'], high_subgrade=payload['high_subband'])
            custom_job.id = job_exists.id
            self.db_session.merge(custom_job)
        self.db_session.commit()

        custom_job_sql = self.db_session.query(JobCustom).filter(
            JobCustom.job_id == payload['job_id']
        ).first()
        if custom_job_sql is None:
            raise RulesException(RulesErrorMessage.JOB_SUB_GRADE_UPDATE_FAILED_SQL,
                                 RulesErrorCode.JOB_SUB_GRADE_UPDATE_FAILED_SQL)

        # Elastic job operations
        existing_job = self.get_elastic(
            self.job_index, payload['job_id'],
            RulesErrorMessage.JOB_NOT_FOUND_ELASTIC,
            RulesErrorCode.JOB_NOT_FOUND_ELASTIC
        )

        existing_job['_source']['sub_grade_range'] = {
            "low_subgrade": custom_job_sql.low_subgrade,
            "high_subgrade": custom_job_sql.high_subgrade
        }

        self.update_elastic(
            self.job_index, existing_job['_source'], payload['job_id'],
            RulesErrorMessage.JOB_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.JOB_UPDATE_FAILED_ELASTIC
        )

    def upsert_project_master_custom(self, payload: Dict, flag=0):
        """
        Upsert the HCL Project master custom
        """
        if flag:
            project_ids = payload.get('project_ids', [])
            project_codes = []
            for project_id in project_ids:
                project_master_custom = self.db_session.query(ProjectMasterCustom).filter(
                    ProjectMasterCustom.project_id == project_id,
                    ).first()
                project_master_custom = {'project_id':project_master_custom.project_id,
                                        'project_l0_code':project_master_custom.project_l0_code,
                                        'project_l1_code':project_master_custom.project_l1_code,
                                        'project_l2_code':project_master_custom.project_l2_code,
                                        'project_l3_code':project_master_custom.project_l1_code}

                project_codes.append(project_master_custom)

            return project_codes

        project_master_custom = self.db_session.query(ProjectMasterCustom).filter(
            ProjectMasterCustom.project_id == payload['project_id'],
        ).first()
        if project_master_custom is None:
            project_master_custom = ProjectMasterCustom(project_id=payload['project_id'],
                                                        project_l0_code=payload['project_l0_code'],
                                                        project_l1_code=payload['project_l1_code'],
                                                        project_l2_code=payload['project_l2_code'],
                                                        project_l3_code=payload['project_l3_code']
                                                        )
            self.db_session.add(project_master_custom)
        else:
            project_master_custom_new = ProjectMasterCustom(project_id=payload['project_id'],
                                                        project_l0_code=payload['project_l0_code'],
                                                        project_l1_code=payload['project_l1_code'],
                                                        project_l2_code=payload['project_l2_code'],
                                                        project_l3_code=payload['project_l3_code']
                                                        )
            project_master_custom_new.id = project_master_custom.id
            self.db_session.merge(project_master_custom_new)
        self.db_session.commit()

        project_master_custom = self.db_session.query(ProjectMasterCustom).filter(
            ProjectMasterCustom.project_id == payload['project_id']
        ).first()

        if project_master_custom is None:
            raise RulesException(RulesErrorMessage.CANDIDATE_APPLICATION_UPDATE_FAILED_SQL,
                                 RulesErrorCode.CANDIDATE_APPLICATION_UPDATE_FAILED_SQL)

