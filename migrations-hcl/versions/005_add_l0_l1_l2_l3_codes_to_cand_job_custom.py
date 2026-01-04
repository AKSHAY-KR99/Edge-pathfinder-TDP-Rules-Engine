from sqlalchemy import *

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    candidate_custom_details = Table('candidate_custom', metadata, autoload=True)
    #NOTE: l0,l1,l2,l3 codes are mapped from IWO project_l1,l2,l3,l4 from supply all
    cand_l0_code = Column('l0_code', String(50), nullable=True)
    cand_l1_code = Column('l1_code', String(50), nullable=True)
    cand_l2_code = Column('l2_code', String(50), nullable=True)
    cand_l3_code = Column('l3_code', String(50), nullable=True)
    cand_l0_code.create(candidate_custom_details)
    cand_l1_code.create(candidate_custom_details)
    cand_l2_code.create(candidate_custom_details)
    cand_l3_code.create(candidate_custom_details)

    #Add to Job custom
    job_custom_details = Table('job_custom', metadata, autoload=True)
    #NOTE: l0,l1,l2,l3 codes are mapped from IWO project_l1,l2,l3,l4 from demand
    job_l0_code = Column('l0_code', String(50), nullable=True)
    job_l1_code = Column('l1_code', String(50), nullable=True)
    job_l2_code = Column('l2_code', String(50), nullable=True)
    job_l3_code = Column('l3_code', String(50), nullable=True)
    job_l0_code.create(job_custom_details)
    job_l1_code.create(job_custom_details)
    job_l2_code.create(job_custom_details)
    job_l3_code.create(job_custom_details)

def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    candidate_custom_details = Table('candidate_custom', metadata, autoload=True)
    candidate_custom_details.c.l0_code.drop()
    candidate_custom_details.c.l1_code.drop()
    candidate_custom_details.c.l2_code.drop()
    candidate_custom_details.c.l3_code.drop()

    job_custom_details = Table('job_custom', metadata, autoload=True)
    job_custom_details.c.l0_code.drop()
    job_custom_details.c.l1_code.drop()
    job_custom_details.c.l2_code.drop()
    job_custom_details.c.l3_code.drop()
