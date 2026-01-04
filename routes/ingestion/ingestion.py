# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
import rollbar

from data_management.base_controllers.candidate_management import CandidateManagement
from data_management.base_controllers.project_management import ProjectManagement
from data_management.base_controllers.job_management import JobManagement
from marshmallow import ValidationError
from sqlalchemy.exc import DatabaseError

from app import app
from flask import request
from flask import Blueprint
from flask_restful import Api, Resource

from exception.rule_error import RulesErrorCode, RulesErrorMessage
from exception.rules_exception import RulesException, CustomException
from tenancy.tenancy_checker import fetch_tenant
from input_reciever.validation_check import check_input_validation, validate_payload
from data_management.data_management_interface import DataManagementInterface
from utils.app_response import get_response

ingestion_blueprint = Blueprint('ingestion', __name__)
ingestion_api = Api(ingestion_blueprint)


@ingestion_api.resource('/')
class Home(Resource):

    def post(self):
        return {'response': True}, 200


@ingestion_api.resource('/candidate')
class CandidateCustom(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = request.get_json()
            if 'group_working_atc' in payload:
                payload['cwl'] = payload.pop('group_working_atc')
            print('Candidate payload:', payload)
            payload = validate_payload('candidate', kwargs['classes']['candidate'], payload)
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_candidate(payload)
            return get_response(None, "Custom Candidate upserted.", 2010, True), 201
        except ValidationError as err:
            print(err)
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            print(err)
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            print(ex)
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500


@ingestion_api.resource('/job')
class JobCustom(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('job', kwargs['classes']['job'], request.get_json())
            dm_interface: JobManagement = DataManagementInterface(
                'job_management',
                kwargs['classes']['job_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_job(payload)
            return get_response(None, "Custom Job upserted.", 2010, True), 201
        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500


@ingestion_api.resource('/candidate_project','/candidate_project/<candidate>')
class CandidateProjectCustom(Resource):
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['candidate_project'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            if kwargs.get("candidate"):
                dm_interface.upsert_candidate_project(payload, candidate_partial_update=True)
            else:
                dm_interface.upsert_candidate_project(payload)
            return get_response(None, "Candidate project upsert.", 2010, True), 201
        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def put(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['candidate_project'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.update_candidate_project(payload)
            return get_response(None, "Candidate project update", 2010, True), 201
        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def delete(self, *args, **kwargs):
        try:
            payload = request.get_json()
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.delete_candidate_project(payload)
            return {'response': 'success', 'message': 'Candidate project record deleted successfully'}, 200
        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            rollbar.report_exc_info()
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500


@ingestion_api.resource('/candidate_cdp_status')
class CandidateCDPCustom(Resource):
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['candidate_cdp_status'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_candidate_cdp_status(payload)
            return get_response(None, "Candidate CDP status updated.", 2010, True), 201
        except  ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            return get_response(None, "Something went wrong.", 5000, False), 500


@ingestion_api.resource('/candidate_application_status')
class CandidateApplicationStatus(Resource):
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['candidate_application_status'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_candidate_application_status(payload)
            return get_response(None, 'application status updated'), 201

        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as err:
            print(err)
            return get_response('failure', 'Something went wrong', 5000, False), 500


@ingestion_api.resource('/applications', '/applications/<iwo>')
class CandidateApplication(Resource):
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['candidate_application_status'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_application(payload, kwargs.get("iwo"))
            return get_response(None, 'application status updated'), 201

        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as err:
            print(err)
            return get_response(err.args, 'Something went wrong', 5000, False), 500


@ingestion_api.resource('/job_grade_subgrade')
class CustomGradeSubGradeIngestionResource(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            _payload = request.get_json()
            if 'entity' not in _payload:
                raise CustomException({"entity": ["missing required field"]}, RulesErrorCode.INPUT_VALIDATION.value)

            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface

            if _payload['entity'] == 'custom_data_grade_range':
                payload = validate_payload('candidate', kwargs['classes']['job_grade'], request.get_json())
                dm_interface.upsert_job_grade(payload)
                return get_response(None, "Job grade updated."), 201
            elif _payload['entity'] == 'custom_data_sub_grade_range':
                payload = validate_payload('candidate', kwargs['classes']['job_sub_grade'], request.get_json())
                dm_interface.upsert_job_sub_grade(payload)
                return get_response(None, "Job sub grade updated."), 201
            else:
                raise RulesException(RulesErrorMessage.UNKNOWN_ENTITY, RulesErrorCode.UNKNOWN_ENTITY)

        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as err:
            return get_response('failure', 'Something went wrong', 5000, False), 500


@ingestion_api.resource('/project_master_custom')
class ProjectMasterCustom(Resource):
    '''
    This is for HCL projects code to calculate 18 months rule
    '''
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['project_master_custom'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_project_master_custom(payload)
            return get_response(None, 'application status updated'), 201

        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as err:
            print(err)
            return get_response(err.args, 'Something went wrong', 5000, False), 500


@ingestion_api.resource('/group_sbu')
class GroupSBU(Resource):
    """
    This is for Virtusa group sbu table purpose
    """
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('misc', kwargs['classes']['group_sbu'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'misc_management',
                kwargs['classes']['group_sbu'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_group_sbu(payload)
            return get_response(None, 'Group SBU record inserted'), 201

        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as err:
            print(err)
            return get_response(err.args, 'Something went wrong', 5000, False), 500


@ingestion_api.resource('/projects')
class ProjectsCustom(Resource):
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('misc', kwargs['classes']['project'], request.get_json())
            dm_interface: ProjectManagement = DataManagementInterface(
                'project_management',
                kwargs['classes']['project_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_project_manager_id(payload)
            return get_response(None, "Project Manager upserted", 2010, True), 201
        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def put(self, *args, **kwargs):
        try:
            payload = validate_payload('misc', kwargs['classes']['project'], request.get_json())
            dm_interface: ProjectManagement = DataManagementInterface(
                'project_management',
                kwargs['classes']['project_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.update_project_manager_id(payload)
            return get_response(None, "Project Manager updated.", 2010, True), 201
        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as ex:
            print(ex)
            return get_response(None, "Something went wrong.", 5000, False), 500


@ingestion_api.resource('/candidate_allocation')
class CandidateAllocation(Resource):
    """
    Ingestion API to capture candidate allocation details such as
    rotation eligibility and bench status. This API is specifically
    built only for Virtusa tenant
    """
    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            payload = validate_payload('candidate', kwargs['classes']['candidate_allocation'], request.get_json())
            dm_interface: CandidateManagement = DataManagementInterface(
                'candidate_management',
                kwargs['classes']['candidate_management'],
                kwargs['db'],
                kwargs['elastic']
            ).dm_interface
            dm_interface.upsert_candidate_allocation(payload)
            return get_response(None, 'Candidate allocation details inserted'), 201

        except ValidationError as err:
            return get_response(None, err.messages, RulesErrorCode.BAD_REQUEST.value, False), 400
        except (RulesException, CustomException) as err:
            return get_response(None, err.messages, err.code, False), 400
        except DatabaseError as ex:
            message = ex.args if ex.args else 'failure'
            return get_response(message, 'DatabaseError', RulesErrorCode.BAD_REQUEST.value, False), 400
        except Exception as err:
            print(err)
            return get_response(err.args, 'Something went wrong', 5000, False), 500

