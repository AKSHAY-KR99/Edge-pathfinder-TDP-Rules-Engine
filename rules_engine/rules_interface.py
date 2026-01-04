# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from rules_engine.rules_processor.rule_execution import RulesExecution


class RulesInterface:

    def __init__(self, interface_type: str, parameters: dict, elastic, db_session=None):
        self.re_interface = eval('self.run_{}_rules(interface_type, parameters, elastic, db_session)'.format(interface_type))

    def run_pathfinder_dtos_rules(self, interface_type, parameters, elastic):
        rules = RulesExecution(interface_type, elastic)
        results = rules.run_dtos_rules_config(parameters)
        return results

    def run_pathfinder_hcl_stod_rules(self, interface_type, parameters, elastic, db_session=None):
        rules = RulesExecution(interface_type, elastic, db_session)
        results = rules.run_hcl_stod_rules_config(parameters)
        return results

    def run_pathfinder_virtusa_stod_rules(self, interface_type, parameters, elastic, db_session=None):
        rules = RulesExecution(interface_type, elastic, db_session)
        results = rules.run_virtusa_stod_rules_config(parameters)
        return results

    def run_pathfinder_default_stod_rules(self, interface_type, parameters, elastic, db_session=None):
        rules = RulesExecution(interface_type, elastic, db_session)
        results = rules.run_pathfinder_stod_rules_config(parameters)
        return results

    def run_pathfinder_hcl_candidate_status_rules(self, interface_type, parameters, elastic):
        rules = RulesExecution(interface_type, elastic)
        results = rules.run_candidate_status_rules_config(parameters)
        return results

    def run_pathfinder_hcl_application_status_rules(self, interface_type, parameters, elastic):
        rules = RulesExecution(interface_type, elastic)
        results = rules.run_application_status_rules_config(parameters)
        return results

    def run_pathfinder_default_candidate_status_rules(self, interface_type, parameters, elastic):
        rules = RulesExecution(interface_type, elastic)
        results = rules.run_candidate_status_rules_config(parameters)
        return results
