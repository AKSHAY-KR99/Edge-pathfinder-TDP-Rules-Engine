# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

from rules_engine.rule_configurations.controllers.pathfinder_dtos import PathfinderDtoS
from rules_engine.rule_configurations.controllers.hcl_stod import HclStoD
from rules_engine.rule_configurations.controllers.virtusa_stod import VirtusaStoD
from rules_engine.rule_configurations.controllers.pathfinder_stod import PathfinderStoD
from rules_engine.rule_configurations.controllers.hcl_application_status import HclApplicationStatus
from rules_engine.rule_configurations.controllers.hcl_candidate_status import HclAllCandidateStatus
from rules_engine.rule_configurations.controllers.pathfinder_default_application_status import PathfinderApplicationStatus


class ConfigurationsInterface:

    def __init__(self, interface_type: str, parameters: dict, db_session=None):
        self.config_interface = eval('self.{}_configurations(parameters, db_session)'.format(interface_type))

    def pathfinder_dtos_configurations(self, parameters):
        return PathfinderDtoS(parameters)

    def pathfinder_hcl_stod_configurations(self, parameters, db_session):
        return HclStoD(parameters, db_session)

    def pathfinder_virtusa_stod_configurations(self, parameters, db_session):
        return VirtusaStoD(parameters, db_session)

    def pathfinder_default_stod_configurations(self, parameters, db_session):
        return PathfinderStoD(parameters, db_session)

    def pathfinder_hcl_candidate_status_configurations(self, parameters):
        return HclApplicationStatus(parameters)

    def pathfinder_hcl_all_candidate_status_configurations(self, parameters):
        return HclAllCandidateStatus(parameters)

    def pathfinder_default_candidate_status_configurations(self, parameters):
        return PathfinderApplicationStatus(parameters)
