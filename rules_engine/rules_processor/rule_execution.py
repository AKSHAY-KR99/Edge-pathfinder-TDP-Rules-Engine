# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from rules_engine.rule_configurations.configurations_interface import ConfigurationsInterface
from addict import Dict
from elasticsearch7 import exceptions


class RulesExecution:

    def __init__(self, interface_type, elastic, db_session=None):
        self.elastic = elastic
        self.interface_type = interface_type
        self.db_session = db_session

    def run_dtos_rules_config(self, parameters):
        configs = ConfigurationsInterface(self.interface_type, parameters).config_interface
        query = configs.build_query()
        results = self.execute_query(
            query,
            self.elastic['candidate_index'],
            parameters['results_size'],
            parameters['source_fields']
        )
        if len(results) > 0:
            return {'response': True, 'results': results}
        else:
            return {'response': False, 'msg': 'No Results Found'}

    def execute_query(self, query, elastic_index, results_size, source_fields=[]):
        if results_size is not None:
            query['size'] = results_size
        query['size'] = 500
        results = self.elastic['obj'].search(index=elastic_index, body=query, _source=source_fields)

        return_results = False
        if len(results['hits']['hits']) > 0:
            return_results = results['hits']['hits']
        return return_results

    def run_stod_rules_config(self, parameters):
        # Fetch Candidate Details from Elastic
        candidate_details = self.elastic['obj'].get_source(
            index=self.elastic['candidate_index'], id=parameters['query_params']['candidate_id']
        )
        applications_index_query = Dict()
        applications_index_query.query.match.candidate_id = parameters['query_params']['candidate_id']
        applications_list = self.execute_query(applications_index_query.to_dict(),
                                               self.elastic['application_index'],
                                               parameters['results_size']
                                               )
        # Assigning the Candidate Details from Elastic to the parameters for rules construction
        parameters['candidate_details'] = candidate_details
        parameters['applications_list'] = applications_list

        # Initialize the Rules Configuration for the Supply to Demand(stod)
        configs = ConfigurationsInterface(self.interface_type, parameters).config_interface

        # Build the Elastic Query based on the rules, which will filter out any unwanted result.
        query = configs.build_query()

        # Execute the Elastic Query which is generated in the previous step
        results = self.execute_query(
            query,
            self.elastic['job_index'],
            parameters['results_size'],
            parameters['source_fields'],
        )

        if results is not False:
            # Apply any rules which require custom messages to be shown to the user using post_process_results
            processed_result = configs.post_process_results(results)
            return {'response': True, 'results': processed_result}
        else:
            return {'response': False, 'msg': 'No Results Found'}

    def run_pathfinder_stod_rules_config(self, parameters):
        try:
            candidate_details = self.elastic['obj'].get_source(
                index=self.elastic['candidate_index'], id=parameters['query_params']['candidate_id']
            )
        except exceptions.NotFoundError:
            return {'response': False, 'msg': 'Candidate Not Found'}
        except exceptions.ElasticsearchException:
            return {'response': False, 'msg': 'Unable to connect to Candidate Elastic'}

        applications_index_query = Dict()
        applications_index_query.query.match.candidate_id = parameters['query_params']['candidate_id']
        applications_list = self.execute_query(applications_index_query.to_dict(),
                                               self.elastic['application_index'],
                                               parameters['results_size']
                                               )
        parameters['candidate_details'] = candidate_details
        parameters['applications_list'] = applications_list
        configs = ConfigurationsInterface(self.interface_type, parameters, self.db_session).config_interface
        query = configs.build_query()
        results = self.execute_query(
            query,
            self.elastic['job_index'],
            parameters['results_size'],
            parameters["source_fields"]
        )
        if results is not False:
            processed_result = configs.post_process_results(results)
            return {'response': True, 'results': processed_result}
        else:
            return {'response': False, 'msg': 'No Results Found'}

    def run_hcl_stod_rules_config(self, parameters):
        try:
            candidate_details = self.elastic['obj'].get_source(
                index=self.elastic['candidate_index'], id=parameters['query_params']['candidate_id']
            )
            #Added below 3lines of code to get the reject applications by LM
            rejected_data = {"query": {"bool": {"must": [{"term": {"candidate_id": ""}},
                                                        {"term": {"rejected": True}},
                                                        {"term": {"application_status": "rejected"}}]
                                                        }
                                    },
                                    "sort": [{"rejected_date": {"order": "desc", "unmapped_type":"date"}}]
                            }
            rejected_data["query"]["bool"]["must"][0]["term"]["candidate_id"] = parameters['query_params']['candidate_id']
            candidate_rejected_details = self.elastic['obj'].search(body=rejected_data, index=self.elastic['application_index'])
        except exceptions.NotFoundError:
            return {'response': False, 'msg': 'Candidate Not Found'}
        except exceptions.ElasticsearchException:
            return {'response': False, 'msg': 'Unable to connect to Candidate Elastic'}

        applications_index_query = Dict()
        applications_index_query.query.match.candidate_id = parameters['query_params']['candidate_id']
        applications_list = self.execute_query(applications_index_query.to_dict(),
                                               self.elastic['application_index'],
                                               parameters['results_size']
                                               )
        parameters['candidate_details'] = candidate_details
        parameters['applications_list'] = applications_list
        parameters['rejected_list_by_lm'] = candidate_rejected_details
        configs = ConfigurationsInterface(self.interface_type, parameters, self.db_session).config_interface
        query = configs.build_query()
        results = self.execute_query(
            query,
            self.elastic['job_index'],
            parameters['results_size'],
            parameters["source_fields"]
        )
        if results is not False:
            processed_result = configs.post_process_results(results)
            return {'response': True, 'results': processed_result}
        else:
            return {'response': False, 'msg': 'No Results Found'}

    def run_virtusa_stod_rules_config(self, parameters):
        try:
            candidate_details = self.elastic['obj'].get_source(
                index=self.elastic['candidate_index'], id=parameters['query_params']['candidate_id']
            )
        except exceptions.NotFoundError:
            return {'response': False, 'msg': 'Candidate Not Found'}
        except exceptions.ElasticsearchException:
            return {'response': False, 'msg': 'Unable to connect to Candidate Elastic'}

        applications_index_query = Dict()
        applications_index_query.query.match.candidate_id = parameters['query_params']['candidate_id']
        applications_list = self.execute_query(applications_index_query.to_dict(),
                                               self.elastic['application_index'],
                                               parameters['results_size']
                                               )
        parameters['candidate_details'] = candidate_details
        parameters['applications_list'] = applications_list
        configs = ConfigurationsInterface(self.interface_type, parameters, self.db_session).config_interface
        query = configs.build_query()
        results = self.execute_query(
            query,
            self.elastic['job_index'],
            parameters['results_size'],
            parameters["source_fields"]
        )
        if results is not False:
            processed_result = configs.post_process_results(results)
            return {'response': True, 'results': processed_result}
        else:
            return {'response': False, 'msg': 'No Results Found'}

    def run_candidate_status_rules_config(self, parameters):
        try:
            candidate_details = self.elastic['obj'].search(
                index=self.elastic['candidate_index'],  body={'size': 1000}
            )
        except exceptions.NotFoundError:
            return {'response': False, 'msg': 'Candidate Not Found'}
        except exceptions.ElasticsearchException:
            return {'response': False, 'msg': 'Unable to connect to Candidate Elastic'}

        parameters['candidate_details'] = candidate_details
        configs = ConfigurationsInterface(self.interface_type, parameters).config_interface
        if len(candidate_details)>0:
            processed_result = configs.post_process_results(parameters)
            return {'response': True, 'results': processed_result}
        else:
            return {'response': False, 'msg': 'No Results Found'}

    def run_application_status_rules_config(self, parameters):
        # try:
        #     candidate_details = self.elastic['obj'].get_source(
        #         index=self.elastic['candidate_index'], id=parameters['query_params']['candidate_id']
        #     )
        # except exceptions.NotFoundError:
        #     return {'response': False, 'msg': 'Candidate Not Found'}
        # except exceptions.ElasticsearchException:
        #     return {'response': False, 'msg': 'Unable to connect to Candidate Elastic'}

        applications_index_query = Dict()
        applications_index_query.query.match.candidate_id = parameters['query_params']['candidate_id']
        applications_list = self.execute_query(applications_index_query.to_dict(),
                                               self.elastic['application_index'],
                                               parameters['results_size']
                                               )
        #parameters['candidate_details'] = candidate_details
        parameters['applications_list'] = applications_list
        configs = ConfigurationsInterface(self.interface_type, parameters).config_interface
        #query = configs.build_query()
        # results = self.execute_query(
        #     query,
        #     self.elastic['job_index'],
        #     parameters['results_size'],
        #     parameters["source_fields"]
        # )
        if len(applications_list)>0:
            processed_result = configs.post_process_results(parameters)
            return {'response': True, 'results': processed_result}
        else:
            return {'response': False, 'msg': 'No Results Found'}
