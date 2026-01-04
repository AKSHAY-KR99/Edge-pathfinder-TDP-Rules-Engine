from addict import Dict
from datetime import datetime
from rules_engine.rule_configurations.controllers.base_rules_class import BaseRulesClass


class HclAllCandidateStatus(BaseRulesClass):

    def __init__(self, parameters):
        self.parameters = parameters

    def post_process_results(self):
        """ All rules which require messages to be returned to the end user can be added here """
        data = self.parameters['candidate_details']
        final_result = []
        for i in data['hits']['hits']:
            candidate_info = {'candidate_id': i['_source']['candidate_id']}
            if i['_source']['deployment_status'] == "AAFD" or "AFD":
                candidate_info['on_bench']=True
            final_result.append(candidate_info)
        return {'response': True, 'results': final_result}

