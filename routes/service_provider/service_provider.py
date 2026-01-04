# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from app import app
from flask import request
from flask import Blueprint
from flask_restful import Api, Resource

from service_layer.base_service.base_provider_service import BaseProviderService
from service_layer.interfaces.provider_interface import ProviderInterface
from tenancy.tenancy_checker import fetch_tenant
from utils.app_response import get_response

provider_blueprint = Blueprint('service_provider', __name__)
provider_api = Api(provider_blueprint)


@provider_api.resource('/job-notification')
class JobNotificationResource(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            data = request.get_json()
            provider_service: BaseProviderService = ProviderInterface(
                db_session=kwargs['db'],
                elastic=kwargs['elastic'],
                provider_param='default'
            ).provider_interface
            response = provider_service.job_notification(data, kwargs['provider'], kwargs['tenant_id'])
            if response and response['status']:
                return get_response(message="Notification published"), 200
            else:
                return get_response(None, response['message'], response['code'], False), 400
        except Exception as ex:
            return get_response(None, ex, 5000, False), 500


@provider_api.resource('/express-interest')
class ExpressInterestResource(Resource):

    @fetch_tenant(db_session=app.config['DB_SESSION'], elastic=app.config['ELASTIC'], provider=app.config['PROVIDER'])
    def post(self, *args, **kwargs):
        try:
            data = request.get_json()
            provider_service: BaseProviderService = ProviderInterface(
                db_session=kwargs['db'],
                elastic=kwargs['elastic'],
                provider_param='default'
            ).provider_interface
            response = provider_service.express_interest(data, kwargs['provider'], kwargs['tenant_id'])
            if response and response['status']:
                return get_response(message="Career Interest published"), 200
            else:
                return get_response(None, response['message'], response['code'], False), 400
        except Exception as ex:
            return get_response(None, ex, 5000, False), 500

