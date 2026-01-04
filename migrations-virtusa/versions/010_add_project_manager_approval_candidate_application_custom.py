from sqlalchemy import *
from migrate import *


def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    candidate_application_custom = Table('candidate_application_custom', metadata, autoload=True)
    project_manager_approval_pending_count = Column('project_manager_approval_pending_count', String(100), nullable=True)
    project_manager_approval_pending_count.create(candidate_application_custom)


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    candidate_application_custom = Table('candidate_application_custom', metadata, autoload=True)
    candidate_application_custom.c.project_manager_approval_pending_count.drop()
