# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from data_management.management_controllers.pf_candidate_management import PFCandidateManagement
from data_management.management_controllers.hcl_candidate_management import HCLCandidateManagement
from data_management.management_controllers.hcl_job_management import HCLJobManagement
from data_management.management_controllers.virtusa_candidate_management import VirtusaCandidateManagement
from data_management.management_controllers.virtusa_job_management import VirtusaJobManagement
from data_management.management_controllers.virtusa_misc_management import VirtusaGroupSBU
from data_management.management_controllers.virtusa_project_management import VirtusaProjectManagement


class DataManagementInterface:

    def __init__(self, interface_type: str, class_name: str, db_session, elastic):
        self.dm_interface = eval('self.{}_obj(class_name, db_session, elastic)'.format(interface_type))

    def candidate_management_obj(self, class_name, db_session, elastic):
        return eval(class_name + '(db_session, elastic)')

    def job_management_obj(self, class_name, db_session, elastic):
        return eval(class_name + '(db_session, elastic)')

    def misc_management_obj(self, class_name, db_session, elastic):
        return eval(class_name + '(db_session, elastic)')

    def project_management_obj(self, class_name, db_session, elastic):
        return eval(class_name + '(db_session, elastic)')


