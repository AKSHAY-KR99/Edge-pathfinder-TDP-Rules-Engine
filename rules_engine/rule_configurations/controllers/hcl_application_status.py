from addict import Dict
from datetime import datetime
from rules_engine.rule_configurations.controllers.base_rules_class import BaseRulesClass


class HclApplicationStatus(BaseRulesClass):

    def __init__(self, parameters):
        self.parameters = parameters

    def build_query(self):
        pass

    def message_list(self):
        pass

    # def build_query(self):
    #     """ Add all query specific logic required to filter the results from elastic can be added here """
    #     main_query = Dict()
    #     main_query.query.bool.must = []
    #     main_query.query.bool.must.append(self.get_ids_query())
    #     # if self.parameters['candidate_details']['bu'] == 'Apps & SI':
    #     #     specific_bu = self.specific_bu_rule(self.specific_bu_list())
    #     #     main_query.query.bool.must.append(specific_bu)
    #     return main_query.to_dict()

    def post_process_results(self, parameters):
        """ All rules which require messages to be returned to the end user can be added here """
        data =parameters["candidate_details"]
        final_results = []
        for i in data['hits']['hits']:
            candidate_info = {'candidate_id': i['_source']['candidate_id']}
            if i['_source'].get('deployment_status') is not None:
                if i['_source']['deployment_status'] in ["AAFD", "AFD"]:
                    candidate_info['on_bench'] = True
            else:
                candidate_info['on_bench'] = False
            final_results.append(candidate_info)
        return {'response': True, 'results': final_results}

