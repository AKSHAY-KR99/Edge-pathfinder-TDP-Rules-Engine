from sqlalchemy import *

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    job_custom_details = Table('job_custom', metadata, autoload=True)
    resource_manager_ids = Column('resource_manager_ids', String(255), nullable=True)
    resource_manager_ids.create(job_custom_details)


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    job_custom_details = Table('resource_manager_ids', metadata, autoload=True)
    job_custom_details.c.resource_manager_ids.drop()
