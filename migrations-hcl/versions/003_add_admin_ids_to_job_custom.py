from sqlalchemy import *

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    job_custom_details = Table('job_custom', metadata, autoload=True)
    admin_ids = Column('admin_ids', String(255), nullable=True)
    admin_ids.create(job_custom_details)


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    job_custom_details = Table('admin_ids', metadata, autoload=True)
    job_custom_details.c.admin_ids.drop()
