from data_management.base_controllers.candidate_management import CandidateManagement
from infrastructure.sql.pathfinder.tables import CandidateCustom
from elasticsearch7 import ElasticsearchException
from sqlalchemy.orm import scoped_session

class PFCandidateManagement(CandidateManagement):

    def __init__(self, db_session, elastic):
        self.db_session = scoped_session(db_session)
        self.elastic = elastic

    def upsert_candidate(self, data):
        candidate_exists = self.db_session.query(CandidateCustom).filter(
            CandidateCustom.candidate_id == data['candidate_id']
        ).first()
        if candidate_exists is None:
            candidate_custom = CandidateCustom(candidate_id=data['candidate_id'], test_field=data['test_field'])
            self.db_session.add(candidate_custom)
        else:
            candidate_custom = CandidateCustom(
                id=str(candidate_exists.id),
                candidate_id=data['candidate_id'],
                test_field=data['test_field']
            )
            self.db_session.merge(candidate_custom)
        self.db_session.commit()

        candidate_details = self.db_session.query(CandidateCustom).filter(
            CandidateCustom.candidate_id == data['candidate_id']
        ).first()

        if candidate_details is None:
            return False
        cand_result = {}
        cand_result['test_field'] = candidate_details.test_field
        payload = {
            'doc': {
                'custom_fields': cand_result
            }
        }
        try:
            # doc_type is not required for Elastic 7.10
            self.elastic['obj'].update(
                index=self.elastic['candidate_index'],
                doc_type='test', body=payload,
                id=data['candidate_id'],
                refresh=True
            )
        except ElasticsearchException as e:
            return False
        return True

    def upsert_candidate_application_status(self, data):
        return True

    def upsert_candidate_project(self, data, candidate_partial_update=False):
        return True

    def update_candidate_project(self, data):
        return True

    def delete_candidate_project(self, data):
        return True

    def upsert_candidate_cdp_status(self, data):
        return True

    def upsert_application(self, data, in_iwo=True):
        return True

    def upsert_job_grade(self, data):
        return True

    def upsert_job_sub_grade(self, data):
        return True

    def upsert_project_master_custom(self, data, flag):
        pass

    def upsert_candidate_allocation(self, data):
        pass

