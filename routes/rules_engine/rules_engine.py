# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

from app import app
from flask import request
from flask import Blueprint
from flask_restful import Api, Resource
from tenancy.tenancy_checker import fetch_tenant
from rules_engine.rules_interface import RulesInterface

re_blueprint = Blueprint('re', __name__)
re_api = Api(re_blueprint)


@re_api.resource('/health-check')
class HealthCheck(Resource):
    def get(self):
        return dict(results="No data found", message='Operation successful', code=2000, success=True), 200


@re_api.resource('/run_dtos_rules')
class DtoSRules(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        payload = request.get_json()
        results = RulesInterface(kwargs['tenant_id'] + '_dtos', payload, kwargs['elastic']).re_interface
        if results['response']:
            return results, 200
        else:
            return results, 202


@re_api.resource('/run_stod_rules')
class StoDRules(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        payload = request.get_json()
        results = RulesInterface(kwargs['tenant_id'] + '_stod', payload, kwargs['elastic'], kwargs['db']).re_interface
        if results['response']:
            return results, 200
        else:
            return results, 202


@re_api.resource('/get_candidate_status')
class GetCandidateStatus(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def get(self, *args, **kwargs):
        payload = {}
        results = RulesInterface(kwargs['tenant_id'] + '_candidate_status', payload, kwargs['elastic']).re_interface
        if results['response']:
            return results, 200
        else:
            return results, 202


@re_api.resource('/get_application_status')
class GetCandidateApplicationStatus(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        payload = request.get_json()
        results = RulesInterface(kwargs['tenant_id'] + '_application_status', payload, kwargs['elastic']).re_interface
        if results['response']:
            return results, 200
        else:
            return results, 202
