
from exception.rule_error import RulesErrorCode, RulesErrorMessage
from exception.rules_exception import RulesException, CustomException
from infrastructure.sql.pathfinder.tables import VirtusaGroupSbu
from sqlalchemy.orm import scoped_session


class VirtusaGroupSBU:

    def __init__(self, db_session, elastic):
        self.db_session = scoped_session(db_session)

    def upsert_group_sbu(self, data):
        group_sbu_exists = self.db_session.query(VirtusaGroupSbu).filter(
            VirtusaGroupSbu.group_sbu_id == data['group_sbu_id']
        ).first()
        group_sbu_custom: VirtusaGroupSbu = VirtusaGroupSbu(
            group_sbu_id=data['group_sbu_id'],
            group_sbu_name=data['group_sbu_name']
        )
        if group_sbu_exists is None:
            self.db_session.add(group_sbu_custom)
        else:
            group_sbu_custom.id = group_sbu_exists.id
            self.db_session.merge(group_sbu_custom)
        self.db_session.commit()

        group_sbu_details: VirtusaGroupSbu = self.db_session.query(VirtusaGroupSbu).filter(
            VirtusaGroupSbu.group_sbu_id == data['group_sbu_id']
        ).first()

        if group_sbu_details is None:
            raise RulesException(
                RulesErrorMessage.JOB_UPDATE_FAILED_SQL,
                RulesErrorCode.JOB_UPDATE_FAILED_SQL
            )
