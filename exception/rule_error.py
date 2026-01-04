from enum import Enum


class RulesErrorCode(Enum):
    """
    These are Rules Engine Internal Error Code.
    """

    OK = "RE 2000"
    CREATED = "RE 2010"
    BAD_REQUEST = "RE 4000"
    INPUT_VALIDATION = "TDP 4001"
    UNKNOWN_ENTITY = "RE 4002"
    NOT_FOUND = "RE 4040"
    CANDIDATE_NOT_FOUND_ELASTIC = "RE 1001"
    CANDIDATE_UPDATE_FAILED_SQL = "RE 1002"
    CANDIDATE_UPDATE_FAILED_ELASTIC = "RE 1003"
    CANDIDATE_PROJECT_NOT_FOUND_ELASTIC = "RE 1004"
    CANDIDATE_PROJECT_UPDATE_FAILED_SQL = "RE 1005"
    CANDIDATE_CDP_STATUS_UPDATE_FAILED_SQL = "RE 1006"
    CANDIDATE_PROJECT_UPDATE_FAILED_ELASTIC = "RE 1007"
    PROJECT_UPDATE_FAILED_SQL = "RE 1008"
    CAND_ALLOC_UPDATE_FAILED_SQL = "RE 1009"
    JOB_NOT_FOUND_ELASTIC = "RE 1020"
    JOB_GRADE_UPDATE_FAILED_SQL = "RE 1021"
    JOB_SUB_GRADE_UPDATE_FAILED_SQL = "RE 1022"
    JOB_UPDATE_FAILED_ELASTIC = "RE 1023"
    JOB_UPDATE_FAILED_SQL = "RE 1024"

    CANDIDATE_APPLICATION_UPDATE_FAILED_SQL = "RE 1040"
    CANDIDATE_APPLICATION_UPDATE_FAILED_ELASTIC = "RE 1041"
    CANDIDATE_APPLICATION_NOT_FOUND_ELASTIC = "RE 1042"


class RulesErrorMessage(Enum):
    """
    These are Rules Engine Internal Error Code.
    """

    OK = "Successful"
    CREATED = "Created"
    BAD_REQUEST = "RE 4000"
    NOT_FOUND = "Not Found"
    UNKNOWN_ENTITY = "Unknown Entity"
    CANDIDATE_NOT_FOUND_ELASTIC = "Candidate not found in elastic"
    CANDIDATE_UPDATE_FAILED_SQL = "Failed to upsert data in Custom Candidate."
    CANDIDATE_UPDATE_FAILED_ELASTIC = "Failed to update data in elastic Candidate."
    CANDIDATE_PROJECT_NOT_FOUND_ELASTIC = "Project not found in elastic Candidate"
    CANDIDATE_PROJECT_UPDATE_FAILED_SQL = "Failed to upsert data in Custom Candidate Project."
    CANDIDATE_CDP_STATUS_UPDATE_FAILED_SQL = "Failed to upsert data in Candidate CDP status"
    CANDIDATE_PROJECT_UPDATE_FAILED_ELASTIC = "Failed to update candidate project data in elastic"
    PROJECT_UPDATE_FAILED_SQL = "Failed to upsert data in Custom Project."
    CAND_ALLOC_UPDATE_FAILED_SQL = "Failed to upsert data for Candidate Allocation."

    JOB_NOT_FOUND_ELASTIC = "Job not found in elastic"
    JOB_GRADE_UPDATE_FAILED_SQL = "Failed to upsert grade in Custom Job"
    JOB_SUB_GRADE_UPDATE_FAILED_SQL = "Failed to upsert sub grade in Custom Job"
    JOB_UPDATE_FAILED_ELASTIC = "Failed to update data in elastic Job."
    JOB_UPDATE_FAILED_SQL = "Failed to upsert data in Custom Job."

    CANDIDATE_APPLICATION_UPDATE_FAILED_SQL = "Failed to upsert data in Candidate Application."
    CANDIDATE_APPLICATION_UPDATE_FAILED_ELASTIC = "Failed to update data in elastic Application index."
    CANDIDATE_APPLICATION_NOT_FOUND_ELASTIC = "Candidate application not found in elastic."
