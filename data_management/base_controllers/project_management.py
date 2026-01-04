import abc


class ProjectManagement(abc.ABC):

    @abc.abstractmethod
    def upsert_project_manager_id(self, data):
        raise NotImplementedError

    @abc.abstractmethod
    def update_project_manager_id(self, data):
        raise NotImplementedError

