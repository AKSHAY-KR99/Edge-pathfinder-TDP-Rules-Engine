# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

from input_reciever.schemas.candidate.pathfinder_candidate import PathfinderCandidate
from input_reciever.schemas.candidate.hcl_candidate import (
    HCLCandidate, HCLCandidateProject, HCLCandidateCDPStatus, HCLCandidateApplication,
    HCLJobGradeSchema, HCLJobSubGradeSchema,HCLProjectMasterCustom
)
from input_reciever.schemas.job.hcl_job import HCLJob
from input_reciever.schemas.candidate.virtusa_candidate import VirtusaCandidate, VirtusaCandidateAllocation
from input_reciever.schemas.candidate.virtusa_candidate import VirtusaCandidateProject
from input_reciever.schemas.job.virtusa_job import VirtusaJob
from input_reciever.schemas.misc.virtusa_misc import VirtusaGroupSBU, VirtusaProjectID


class ReceiverInterface:

    def __init__(self, interface_type: str, class_name: str):
        self.receiver = eval('self.{}_obj(class_name)'.format(interface_type))

    def candidate_obj(self, class_name: str):
        return eval(class_name + '()')

    def job_obj(self, class_name: str):
        return eval(class_name + '()')

    def misc_obj(self, class_name: str):
        return eval(class_name + '()')
