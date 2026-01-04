from sqlalchemy import (
    MetaData, Table, Column, String
)


def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    job_custom = Table('job_custom', metadata, autoload=True)
    grp_sbu_id = Column('grp_sbu_id', String(50), nullable=True)
    grp_sbu_id.create(job_custom)


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    job_custom = Table('job_custom', metadata, autoload=True)
    job_custom.c.grp_sbu_id.drop()

