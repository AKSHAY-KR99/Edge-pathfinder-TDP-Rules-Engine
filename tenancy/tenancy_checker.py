# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

from app import app
from flask import request
from functools import wraps
from sqlalchemy.orm import sessionmaker
from infrastructure.db.db_interface import DBInterface


def replace_tenant(tenant_id: str, from_regex: str, to_regex: str) -> str:
    if tenant_id is not None and from_regex in tenant_id:
        return tenant_id.replace(from_regex, to_regex)
    return tenant_id


def fetch_tenant(db_session, elastic, provider):
    def tenant_spec(func):
        @wraps(func)
        def tenancy_wrapper(*args, **kwargs):
            print("tenant_id before: ", request.headers.get('TENANT-ID'))
            tenant_id = replace_tenant(request.headers.get('TENANT-ID'), '-', '_')
            print("tenant_id after: ", tenant_id)
            if tenant_id is not None and app.config['APP_MODE'] != 'dev':
                tenants = app.config['TENANTS']
                if tenants is not False and app.config['APP_MODE'] != 'dev':
                    if tenants.get(tenant_id, False) is not False:
                        tenant_details = tenants[tenant_id]
                        tenant_db_interface = DBInterface(tenant_details['db'])
                        db_session_obj = sessionmaker(bind=tenant_db_interface.db_interface, twophase=False)
                        elastic_obj = DBInterface(tenant_details.get('elastic')).db_interface
                        tenant_specifications = dict()
                        tenant_specifications['db'] = db_session_obj
                        tenant_specifications['elastic'] = {
                            'obj': elastic_obj,
                            'candidate_index': tenant_details.get('elastic').get('candidate_index'),
                            'job_index': tenant_details.get('elastic').get('job_index'),
                            'application_index': tenant_details.get('elastic').get('application_index')
                        }
                        tenant_specifications['classes'] = tenant_details['classes']
                        tenant_specifications['tenant_id'] = tenant_id
                        tenant_specifications['provider'] = None
                        if tenant_details.get('service_provider', False):
                            tenant_specifications['provider'] = tenant_details['service_provider']
                        tenant_specifications.update(kwargs)
                        return func(*args, **tenant_specifications)
                    else:
                        return {'response': False, 'message': 'Specified Tenant Id has not been configured'}, 403
                elif app.config['APP_MODE'] == 'dev':
                    tenant_specifications = dict()
                    tenant_specifications['db'] = db_session
                    tenant_specifications['elastic'] = {
                        'obj': elastic,
                        'candidate_index': app.config['CANDIDATE_INDEX'],
                        'job_index': app.config['JOB_INDEX'],
                        'application_index': app.config['APPLICATION_INDEX']
                    }
                    tenant_specifications['classes'] = app.config['CLASSES']
                    tenant_specifications['tenant_id'] = tenant_id
                    tenant_specifications['provider'] = app.config.get_config_data('PROVIDER')
                    tenant_specifications.update(kwargs)
                    return func(*args, **tenant_specifications)
                else:
                    return {'response': False, 'message': 'No Tenants Configured'}, 403
            elif app.config['APP_MODE'] == 'dev':
                tenant_specifications = dict()
                tenant_specifications['db'] = db_session
                tenant_specifications['elastic'] = {
                    'obj': elastic,
                    'candidate_index': app.config['CANDIDATE_INDEX'],
                    'job_index': app.config['JOB_INDEX'],
                    'application_index': app.config['APPLICATION_INDEX']
                }
                tenant_specifications['classes'] = app.config['CLASSES']
                tenant_specifications['tenant_id'] = tenant_id
                tenant_specifications['provider'] = provider
                tenant_specifications.update(kwargs)
                return func(*args, **tenant_specifications)
            else:
                return {'response': False, 'message': 'TENANT-ID not found in request header'}, 403

        return tenancy_wrapper

    return tenant_spec
