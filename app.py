# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

import os
import rollbar
import rollbar.contrib.flask
from sys import exit as sys_exit
from twisted.web.server import Site
from twisted.internet import reactor
from sqlalchemy.orm import sessionmaker
from twisted.web.wsgi import WSGIResource
from flask import Flask, got_request_exception
from twisted.python.threadpool import ThreadPool
from infrastructure.db.db_interface import DBInterface
from config_manager.config_manager import ConsulConfigManager, FileConfigManager
from service_layer.controllers.request_controller import RequestsController

app = Flask(__name__)

if 'CONSUL_HOST' in os.environ and 'CONSUL_PORT' in os.environ and os.environ['CONSUL_HOST'] != 'None' and\
        os.environ['CONSUL_PORT'] != 'None' and os.environ['CONSUL_PATH'] != 'None' and\
        os.environ.get('CONSUL_HTTP_SCHEME') != 'None':
    configs = ConsulConfigManager(os.environ.get('CONSUL_HOST'), os.environ.get('CONSUL_PORT'),
                                  os.environ.get('CONSUL_PATH'), os.environ.get('CONSUL_HTTP_SCHEME'))
elif 'RE_CONFIG_PATH' in os.environ and os.environ['RE_CONFIG_PATH'] != 'None':
    configs = FileConfigManager(os.environ.get('RE_CONFIG_PATH'))
else:
    print('No Configuration Manager Found')
    sys_exit(1)

app.config['APP_MODE'] = configs.get_config_data('app').get('mode')
app.config['DATA_PUSH_POOL_MIN_SIZE'] = configs.get_config_data('app').get("DATA_PUSH_POOL_MIN_SIZE",50)
app.config['DATA_PUSH_POOL_MAX_SIZE'] = configs.get_config_data('app').get("DATA_PUSH_POOL_MAX_SIZE",50)
app.config['CLASSES'] = configs.get_config_data('classes')
app.config['TENANTS'] = configs.get_config_data('tenants')
app.config['DB_INTERFACE'] = DBInterface(configs.get_config_data('db'))
app.config['DB_SESSION'] = sessionmaker(bind=app.config['DB_INTERFACE'].db_interface, twophase=False)
app.config['ELASTIC'] = DBInterface(configs.get_config_data('elastic')).db_interface
app.config['CANDIDATE_INDEX'] = configs.get_config_data('elastic').get('candidate_index')
app.config['JOB_INDEX'] = configs.get_config_data('elastic').get('job_index')
app.config['APPLICATION_INDEX'] = configs.get_config_data('elastic').get('application_index')
requests_config = configs.get_config_data('requests')
app.config['REQUESTS_CUSTOM_TIMEOUT'] = requests_config.pop('custom_timeout',10)
app.config['REQUESTS'] = RequestsController(**requests_config)
app.config['PROVIDER'] = configs.get_config_data('service_provider')


@app.before_first_request
def initialize():
    # Rollbar integration function
    rollbar.init(
        configs.get_config_data('rollbar').get('key'),
        configs.get_config_data('rollbar').get('env'),
        root=os.path.dirname(os.path.realpath(__file__)),
    )
    got_request_exception.connect(rollbar.contrib.flask.report_exception, app)


@app.before_request
def before_request_callback():
    print("\n####Before request was made####\n")


@app.after_request
def after_request_func(response):
    print("\n****After request was made****\n")
    return response


from routes.rules_engine import rules_engine
from routes.ingestion import ingestion
from routes.service_provider import service_provider
app.register_blueprint(rules_engine.re_blueprint)
app.register_blueprint(ingestion.ingestion_blueprint)
app.register_blueprint(service_provider.provider_blueprint)


def main(options):
    app.debug = options.debug_mode
    port = options.app_port
    try:
        print('Running Twisted Server on Port: {}'.format(port))
        thread_pool = ThreadPool(app.config.get('DATA_PUSH_POOL_MIN_SIZE'), app.config.get('DATA_PUSH_POOL_MAX_SIZE'))
        thread_pool.start()
        reactor.addSystemEventTrigger('after', 'shutdown', thread_pool.stop)
        resource = WSGIResource(reactor, thread_pool, app)
        site = Site(resource)
        reactor.listenTCP(port, site, interface="0.0.0.0")
        if not reactor.running:
            reactor.run()
    except ImportError:
        sys_exit(1)
