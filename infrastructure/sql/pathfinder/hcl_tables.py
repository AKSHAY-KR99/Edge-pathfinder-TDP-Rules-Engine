# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form


from uuid import uuid4
from sqlalchemy import (
    Table, Column, Integer, String, Date, ForeignKey,
    event, Text, ARRAY, Boolean, DateTime, JSON
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
import pytz
from datetime import datetime

Base = declarative_base()

tz = pytz.timezone('Asia/Kolkata')

class ProjectMasterCustom(Base):
    __tablename__ = 'project_master_custom'
    id = Column('id', UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    project_id = Column('project_id', String(100), nullable=False, unique=True)
    project_l0_code = Column('project_l0_code', String(100), nullable=True)
    project_l1_code = Column('project_l1_code', String(100), nullable=True)
    project_l2_code = Column('project_l2_code', String(100), nullable=True)
    project_l3_code = Column('project_l3_code', String(100), nullable=True)

class CandidateCustom(Base):
    __tablename__ = 'candidate_custom'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), unique=True, nullable=False)
    deployment_status = Column(String(50), nullable=False)
    cwl = Column(String(128), nullable=True)
    l0_code = Column(String(50), nullable=True)
    l1_code = Column(String(50), nullable=True)
    l2_code = Column(String(50), nullable=True)
    l3_code = Column(String(50), nullable=True)
    cwl_code = Column(String(50), nullable=True)
    cwl_description = Column(String(128), nullable=True)
    cdp_mask = Column(Boolean, nullable=True) #Remove once it is supported from product level


class JobCustom(Base):
    __tablename__ = 'job_custom'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    job_id = Column(String(50), unique=False, nullable=False)
    low_grade = Column(String(10), nullable=True)
    high_grade = Column(String(10), nullable=True)
    low_subgrade = Column(String(10), nullable=True)
    high_subgrade = Column(String(10), nullable=True)
    job_flag = Column(String(1), nullable=False, default="Y")
    job_allocation_percent = Column(Integer, nullable=False, default=100)
    group_working_atc = Column(String(100), nullable=True)
    designation = Column(String(100), nullable=True)
    constructs = Column(JSONB, nullable=False, default=[{}])
    resource_manager_ids = Column(String(300), nullable=True)
    tpg_manager_ids = Column(String(255), nullable=True)
    admin_ids = Column(String(255), nullable=True)
    l0_code = Column(String(50), nullable=True)
    l1_code = Column(String(50), nullable=True)
    l2_code = Column(String(50), nullable=True)
    l3_code = Column(String(50), nullable=True)
    cwl_code = Column(String(50), nullable=True)
    cwl_description = Column(String(128), nullable=True)

