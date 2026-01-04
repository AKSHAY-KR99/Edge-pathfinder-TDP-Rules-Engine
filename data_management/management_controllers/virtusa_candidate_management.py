from data_management.base_controllers.candidate_management import CandidateManagement
from sqlalchemy.exc import DatabaseError
from exception.rule_error import RulesErrorCode, RulesErrorMessage
from exception.rules_exception import RulesException
from infrastructure.sql.pathfinder.tables import CandidateCustom, CandidateProjectsCustom, Project, Account,\
    CandidateApplicationCustom, ProjectCandidate, VirtusaCandidateAllocation
from elasticsearch7 import ElasticsearchException
from sqlalchemy.orm import scoped_session
from utils.db_utils import delete_record_from_elastic
from typing import Dict
import pytz
from datetime import datetime


class VirtusaCandidateManagement(CandidateManagement):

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
        candidate_custom: CandidateCustom = CandidateCustom(
            candidate_id=data['candidate_id'],
            deployment_status=data['deployment_status'],
            cwl=data.get("cwl", None),
            billable_flag=data.get("billable_flag"),
            allocation_target=data.get("allocation_target")
        )
        if candidate_exists is None:
            self.db_session.add(candidate_custom)
        else:
            candidate_custom.id = candidate_exists.id #str(candidate_exists.id)
            candidate_custom.constructs = candidate_exists.constructs
            self.db_session.merge(candidate_custom)
        self.db_session.commit()

        candidate_details: CandidateCustom = self.db_session.query(CandidateCustom).filter(
            CandidateCustom.candidate_id == data['candidate_id']
        ).first()
        self.db_session.close()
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

        existing_data = self.get_project_details_from_custom_table(candidate_id, existing_data)
        existing_data['_source']['deployment_status'] = candidate_details.deployment_status
        existing_data['_source']['cwl'] = candidate_details.cwl
        existing_data['_source']['billable_flag'] = candidate_details.billable_flag
        existing_data['_source']['allocation_target'] = candidate_details.allocation_target

        self.update_elastic(
            self.candidate_index, existing_data['_source'], candidate_id,
            RulesErrorMessage.CANDIDATE_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_UPDATE_FAILED_ELASTIC
        )

    def get_project_details_from_custom_table(self, candidate_id, existing_data):
        existing_data['_source']['project_candidate'] = []
        candidate_project_details = self.db_session.query(CandidateProjectsCustom).filter(
            CandidateProjectsCustom.candidate_id == candidate_id)
        if candidate_project_details:
            for proj_cnd in candidate_project_details:
                cand_proj_identifier = self.db_session.query(ProjectCandidate).filter(
                    ProjectCandidate.cand_proj_id == proj_cnd.cand_proj_id
                ).first()
                cand_proj_id = cand_proj_identifier.cand_proj_id if cand_proj_identifier else ''
                for const in proj_cnd.constructs:
                    existing_data['_source']['project_candidate'].append({
                        'project_id': proj_cnd.project_id,
                        'start_date': const.get('startDate', ''),
                        'end_date': const.get('endDate', ''),
                        'billability_type': const.get('billabilityType', ''),
                        'allocation_percentage': const.get('allocPercentage', 0),
                        'cand_proj_id': cand_proj_id
                    })
        return existing_data

    def get_candidate_allocation_details(self, candidate_id):
        """
        Get the candidate allocation details like bench status
        and rotation eligibility
        :param candidate_id:
        :return:
        """
        cand_alloc_details = self.db_session.query(VirtusaCandidateAllocation).filter(
            VirtusaCandidateAllocation.candidate_id == candidate_id
        ).first()
        self.db_session.close()
        return cand_alloc_details

    def get_project_details_for_project(self, candidate_id, candidate_project_details):
        """
        Fetch details like location, account name for the projects assigned
        to the candidate
        :param candidate_id:
        :param candidate_project_details:
        :return:
        """
        project_locations = []
        project_account_ids = []
        acc_details = []
        for project in candidate_project_details:
            project_id = project['project_id']
            projects_custom = self.db_session.query(CandidateProjectsCustom).filter(
                CandidateProjectsCustom.project_id == project_id,
                CandidateProjectsCustom.candidate_id == candidate_id
            ).first()
            self.db_session.close()
            if projects_custom:
                project_location_detail = {
                    'project_id': projects_custom.project_id,
                    'project_location': projects_custom.group_working_atc
                }
                project_locations.append(project_location_detail)

            project_account = self.db_session.query(Project).filter(
                Project.project_id == project_id
            ).first()
            self.db_session.close()
            project_account_info = None
            if project_account:
                if project_account.account_id and project_account.project_id:
                    project_to_acc_id_mapping = {
                        'project_id': project_account.project_id,
                        'account_id': project_account.account_id
                    }
                    project_account_ids.append(project_to_acc_id_mapping)

                if project_account.account_id:
                    project_account_info = self.db_session.query(Account).filter(
                        Account.id == project_account.account_id
                    ).first()
                    self.db_session.close()
            if project_account_info:
                acc_mapping = {
                    'account_id': project_account_info.id,
                    'account_name': project_account_info.account_name
                }
                acc_details.append(acc_mapping)
        return project_locations, project_account_ids, acc_details

    def upsert_candidate_project(self, data, candidate_partial_update=False):
        candidate_project_exists = self.db_session.query(CandidateProjectsCustom).filter(
            CandidateProjectsCustom.candidate_id == data['candidate_id'],
            CandidateProjectsCustom.cand_proj_id == data['cand_proj_id']
        ).first()
        self.db_session.close()
        candidate_project_custom = CandidateProjectsCustom(
            candidate_id=data['candidate_id'],
            project_id=data['project_id'],
            billing_status=data.get('billing_status'),
            group_working_atc=data.get('group_working_atc'),
            sbu_rm_id=data.get('sbu_rm_id'),
            location_rm_id=data.get('location_rm_id'),
            cand_proj_id=data.get('cand_proj_id'),
            constructs=data.get('constructs', [{}])
        )
        if candidate_project_exists is None:
            self.db_session.add(candidate_project_custom)
        else:
            candidate_project_custom.id = candidate_project_exists.id  # str(candidate_project_exists.id)
            # candidate_project_exists.constructs = data.get('constructs', [{}])
            self.db_session.merge(candidate_project_custom)
        self.db_session.commit()

        candidate_project_details = self.db_session.query(CandidateProjectsCustom).filter(
            CandidateProjectsCustom.candidate_id == data['candidate_id'],
            CandidateProjectsCustom.project_id == data['project_id']
        ).first()
        self.db_session.close()
        if candidate_project_details is None:
            raise RulesException(RulesErrorMessage.CANDIDATE_PROJECT_UPDATE_FAILED_SQL,
                                 RulesErrorCode.CANDIDATE_PROJECT_UPDATE_FAILED_SQL)

        candidate_id = data['candidate_id']

        existing_data = self.get_elastic(
            self.candidate_index, candidate_id,
            RulesErrorMessage.CANDIDATE_NOT_FOUND_ELASTIC,
            RulesErrorCode.CANDIDATE_NOT_FOUND_ELASTIC
        )

        if candidate_partial_update:
            if 'project_candidate' in existing_data['_source'].keys() and existing_data['_source']['project_candidate']:
                existing_project_candidate = existing_data['_source']['project_candidate']
            else:
                existing_project_candidate = []
            for construct in data.get('constructs'):
                project_details = {'project_id': candidate_project_details.project_id,
                                   'start_date': construct.get('startDate'),
                                   'end_date': construct.get('endDate'),
                                   'billability_type': construct.get('billabilityType'),
                                   'allocation_percentage': construct.get('allocPercentage'),
                                   'cand_proj_id': data.get('cand_proj_id', '')}
                update_existing_project_candidate_status = True
                for idx, prj_details in enumerate(existing_project_candidate):
                    if prj_details["project_id"] == candidate_project_details.project_id and \
                        prj_details["start_date"] == construct.get('startDate') and \
                        prj_details["end_date"] == construct.get('endDate'):

                        #------ replace the dict with updated values ----
                        existing_project_candidate[idx]["billability_type"] = construct.get('billabilityType')
                        existing_project_candidate[idx]["allocation_percentage"] = construct.get('allocPercentage')
                        existing_project_candidate[idx]["cand_proj_id"] = data.get('cand_proj_id','')
                        update_existing_project_candidate_status = False
                if update_existing_project_candidate_status:
                    existing_project_candidate.append(project_details)
            existing_data['_source']['project_candidate'] = existing_project_candidate
            self.update_elastic(
                self.candidate_index, existing_data['_source'], candidate_id,
                RulesErrorMessage.CANDIDATE_UPDATE_FAILED_ELASTIC,
                RulesErrorCode.CANDIDATE_UPDATE_FAILED_ELASTIC
            )
            candidate_exists = self.db_session.query(CandidateCustom).filter(
                CandidateCustom.candidate_id == data['candidate_id']
            ).first()
            self.db_session.close()
            if candidate_exists:
                candidate_custom: CandidateCustom = CandidateCustom(
                    candidate_id=data['candidate_id'],
                    deployment_status=candidate_exists.deployment_status,
                    cwl=candidate_exists.cwl,
                    billable_flag=candidate_exists.billable_flag,
                    allocation_target=candidate_exists.allocation_target
                )
                candidate_custom.id = candidate_exists.id  # str(candidate_exists.id)
                candidate_custom.constructs = existing_data['_source']['project_candidate']
                # if candidate_exists.constructs is None:
                #     candidate_custom.constructs = data.get('constructs')  # candidate_exists.constructs
                # else:
                #     for construct in data.get('constructs'):
                #         if construct not in candidate_custom.constructs:
                #             candidate_custom.constructs.append(construct)
                self.db_session.merge(candidate_custom)
                self.db_session.commit()

    def update_candidate_project(self, data):
        """
        Update the project candidate construct info in elastic based on the unique
        identifier cand_proj_id
        :param data:
        :return:
        """
        candidate_id = data['candidate_id']
        existing_data = self.get_elastic(
            self.candidate_index, candidate_id,
            RulesErrorMessage.CANDIDATE_NOT_FOUND_ELASTIC,
            RulesErrorCode.CANDIDATE_NOT_FOUND_ELASTIC
        )
        candidate_project_constructs = []
        constructs_delete_query = {
            "script": {
                "source": "ctx._source.project_candidate.removeIf(project -> project.cand_proj_id == params.proj_id)",
                "params": {
                    "proj_id": data['cand_proj_id']
                }
            }
        }
        if 'project_candidate' in existing_data['_source'].keys() and existing_data['_source']['project_candidate']:
            # delete all existing constructs for update operation
            delete_record_from_elastic(self.elastic['obj'], self.candidate_index, constructs_delete_query, data['candidate_id'])

        renewed_data = self.get_elastic(
            self.candidate_index, candidate_id,
            RulesErrorMessage.CANDIDATE_NOT_FOUND_ELASTIC,
            RulesErrorCode.CANDIDATE_NOT_FOUND_ELASTIC
        )
        # insert all the constructs received in the payload
        for construct in data.get('constructs'):
            project_details = {'project_id': data.get('project_id', ''),
                               'start_date': construct.get('startDate'),
                               'end_date': construct.get('endDate'),
                               'billability_type': construct.get('billabilityType'),
                               'allocation_percentage': construct.get('allocPercentage'),
                               'cand_proj_id': data.get('cand_proj_id', '')}
            renewed_data['_source']['project_candidate'].append(project_details)
        self.update_elastic(
            self.candidate_index, renewed_data['_source'], candidate_id,
            RulesErrorMessage.CANDIDATE_UPDATE_FAILED_ELASTIC,
            RulesErrorCode.CANDIDATE_UPDATE_FAILED_ELASTIC
        )
        # --- Update candidate_project_custom and candidate_custom table in db---
        candidate_project_details = self.db_session.query(CandidateProjectsCustom).filter(
            CandidateProjectsCustom.candidate_id == data['candidate_id'],
            CandidateProjectsCustom.cand_proj_id == data['cand_proj_id']
        ).first()
        self.db_session.close()
        if candidate_project_details:
            candidate_project_details.candidate_id = data.get("candidate_id")
            candidate_project_details.project_id = data.get("project_id")
            candidate_project_details.billing_status = data.get("billing_status")
            candidate_project_details.group_working_atc = data.get("group_working_atc")
            candidate_project_details.sbu_rm_id = data.get("sbu_rm_id")
            candidate_project_details.location_rm_id = data.get("location_rm_id")
            candidate_project_details.constructs = data.get("constructs")
            candidate_project_details.cand_proj_id = data.get("cand_proj_id")

        self.db_session.merge(candidate_project_details)
        self.db_session.commit()

        candidate_exists = self.db_session.query(CandidateCustom).filter(
            CandidateCustom.candidate_id == data.get("candidate_id")
        ).first()
        if candidate_exists:
            candidate_custom: CandidateCustom = CandidateCustom(
                candidate_id=data['candidate_id'],
                deployment_status=candidate_exists.deployment_status,
                cwl=candidate_exists.cwl,
                billable_flag=candidate_exists.billable_flag,
                allocation_target=candidate_exists.allocation_target
            )
            candidate_custom.id = candidate_exists.id  # str(candidate_exists.id)
            candidate_custom.constructs = renewed_data['_source']['project_candidate']
            self.db_session.merge(candidate_custom)
            self.db_session.commit()

    def delete_candidate_project(self, data):
        """
        Delete the candidate project from custom table based on the unique
        identifier cand_proj_id
        :param data:
        :return:
        """
        try:
            self.db_session.query(CandidateProjectsCustom).filter(
                CandidateProjectsCustom.cand_proj_id == data.get('cand_proj_id', '')
            ).delete()
            self.db_session.commit()
        except Exception:
            raise DatabaseError

    def upsert_candidate_allocation(self, data):
        cand_alloc_exists = self.db_session.query(VirtusaCandidateAllocation).filter(
            VirtusaCandidateAllocation.candidate_id == data['candidate_id']
        ).first()
        active_allocation = future_allocation = virtual_bench = rotation_eligible = False
        if cand_alloc_exists:
            active_allocation = cand_alloc_exists.has_active_allocation
            future_allocation = cand_alloc_exists.has_future_allocation
            virtual_bench = cand_alloc_exists.is_virtual_bench
            rotation_eligible = cand_alloc_exists.is_rotation_eligible
        cand_alloc: VirtusaCandidateAllocation = VirtusaCandidateAllocation(
            candidate_id=data['candidate_id'],
            has_active_allocation=data.get('has_active_allocation', active_allocation),
            has_future_allocation=data.get('has_future_allocation', future_allocation),
            is_virtual_bench=data.get('is_virtual_bench', virtual_bench),
            is_rotation_eligible=data.get('is_rotation_eligible', rotation_eligible)
        )
        if cand_alloc_exists is None:
            self.db_session.add(cand_alloc)
        else:
            cand_alloc.id = cand_alloc_exists.id
            self.db_session.merge(cand_alloc)
        self.db_session.commit()

        cand_alloc_details: VirtusaCandidateAllocation = self.db_session.query(VirtusaCandidateAllocation).filter(
            VirtusaCandidateAllocation.candidate_id == data['candidate_id']
        ).first()

        if cand_alloc_details is None:
            raise RulesException(
                RulesErrorMessage.CAND_ALLOC_UPDATE_FAILED_SQL,
                RulesErrorCode.CAND_ALLOC_UPDATE_FAILED_SQL
            )

    def upsert_candidate_cdp_status(self,data):
        pass

    def upsert_candidate_application_status(self, data):
        upsert_candidate_application_status = self.db_session.query(CandidateApplicationCustom).filter(
            CandidateApplicationCustom.candidate_id == data['candidate_id'],
            CandidateApplicationCustom.job_id == data['job_id']
        ).first()
        candidate_app = CandidateApplicationCustom(
            candidate_id=data['candidate_id'],
            job_id=data['job_id'],
            rejected=data.get('rejected'),
            rejected_date=data.get('rejected_date'),
            reason=data.get('reason',''),
            application_status=data['application_status'],
            iwo_status=None,
            additional_comment=data.get('additional_comment',''),
            applied_on=datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S')
        )
        if upsert_candidate_application_status is None:
            self.db_session.add(candidate_app)
        else:
            candidate_app.id = upsert_candidate_application_status.id
            candidate_app.iwo_status = upsert_candidate_application_status.iwo_status
            candidate_app.applied_on = upsert_candidate_application_status.applied_on
            candidate_app.reason = data.get('reason') or upsert_candidate_application_status.reason
            candidate_app.additional_comment = data.get('additional_comment') or upsert_candidate_application_status.additional_comment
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
            'rejected': candidate_app_status.rejected,
            'rejected_date': candidate_app_status.rejected_date,
            'reason': candidate_app_status.reason,
            'application_status': candidate_app_status.application_status,
            'iwo_status': candidate_app_status.iwo_status,
            'change_in_iwo': candidate_app_status.change_in_iwo,
            'additional_comment': candidate_app_status.additional_comment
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

    def _prepare_data_for_application(self, data: Dict, in_iwo) -> Dict:
        return_payload = {
            'candidate_id': data['candidate_id'].strip(),
            'job_id': data['job_id'].strip(),
            'rejected': None,
            'rejected_date': None,
            'reason': None,
            'application_status': None,
            'iwo_status': None,
            'change_in_iwo': False
        }
        if data.get('rejected', False):
            return_payload['rejected'] = data['rejected']
        if data.get('rejected_date', False):
            return_payload['rejected_date'] = data['rejected_date']
        if data.get('reason', None) is not None:
            return_payload['reason'] = data['reason']
        if data.get('application_status', False):
            return_payload['application_status'] = data['application_status']
        if data.get('iwo_status', False):
            return_payload['iwo_status'] = data['iwo_status']
        if in_iwo:
            return_payload['change_in_iwo'] = True

        return return_payload

    def upsert_application(self, payload, in_iwo=False):
        """
                It will upsert application status which we get through data pipeline from IWO.

                :param payload: request payload
                :return:
                """
        data = self._prepare_data_for_application(payload, in_iwo)
        application = self.db_session.query(CandidateApplicationCustom).filter(
            CandidateApplicationCustom.candidate_id == data['candidate_id'],
            CandidateApplicationCustom.job_id == data['job_id']
        ).first()
        candidate_app = CandidateApplicationCustom(
            candidate_id=data['candidate_id'],
            job_id=data['job_id'],
            rejected=data['rejected'],
            rejected_date=data['rejected_date'],
            reason=data['reason'],
            application_status=data['application_status'],
            iwo_status=data['iwo_status'],
            change_in_iwo=data['change_in_iwo']
        )
        if application is None:
            self.db_session.add(candidate_app)
        else:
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
            'rejected': candidate_app_status.rejected,
            'rejected_date': candidate_app_status.rejected_date,
            'reason': candidate_app_status.reason,
            'application_status': candidate_app_status.application_status,
            'iwo_status': candidate_app_status.iwo_status,
            'change_in_iwo': candidate_app_status.change_in_iwo,
            'additional_comment': candidate_app_status.additional_comment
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

    def upsert_job_grade(self,data):
        pass

    def upsert_job_sub_grade(self,data):
        pass

    def upsert_project_master_custom(self, data, flag):
        pass


