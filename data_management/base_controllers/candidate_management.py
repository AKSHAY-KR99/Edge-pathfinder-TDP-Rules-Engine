import abc


class CandidateManagement(abc.ABC):

    @abc.abstractmethod
    def upsert_candidate(self, data):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_candidate_project(self, data, candidate_partial_update=False):
        raise NotImplementedError

    @abc.abstractmethod
    def update_candidate_project(self, data):
        raise NotImplementedError

    @abc.abstractmethod
    def delete_candidate_project(self, data):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_candidate_cdp_status(self,data):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_candidate_application_status(self,data):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_application(self, data, in_iwo=True):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_job_grade(self,data):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_job_sub_grade(self,data):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_project_master_custom(self, data, flag):
        raise NotImplementedError

    @abc.abstractmethod
    def upsert_candidate_allocation(self, data):
        raise NotImplementedError
