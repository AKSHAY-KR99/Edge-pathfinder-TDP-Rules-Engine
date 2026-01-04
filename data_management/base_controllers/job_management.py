import abc


class JobManagement(abc.ABC):

    @abc.abstractmethod
    def upsert_job(self,data):
        raise NotImplementedError

