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


class CandidateCustom(Base):
    __tablename__ = 'candidate_custom'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), unique=True, nullable=False)
    deployment_status = Column(String(50), nullable=False)
    cwl = Column(String(128), nullable=True)
    ##group_working_atc = Column(String(128), nullable=False)
    billable_flag = Column(Boolean, nullable=False)
    allocation_target = Column(Integer, nullable=False)
    constructs = Column(JSONB, nullable=True)


class CandidateProjectsCustom(Base):
    __tablename__ = 'candidate_project_custom'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), unique=False, nullable=False)
    project_id = Column(String(50), unique=False, nullable=False)
    billing_status = Column(String(50), unique=False, nullable=True)
    group_working_atc = Column(String(50), nullable=True)
    sbu_rm_id = Column(ARRAY(String(50)), nullable=True)
    location_rm_id = Column(ARRAY(String(50)), nullable=True)
    constructs = Column(JSONB, nullable=False, default=[{}])
    cand_proj_id = Column(String(100), nullable=True)


class Project(Base):
    __tablename__ = 'project_job'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    name = Column(String(100), unique=False, nullable=False)
    short_name = Column(String(50), unique=False, nullable=True)
    project_id = Column(String(100), unique=False, nullable=False)
    status = Column(String(50), unique=False, nullable=False)
    cost_center = Column(String(255), unique=False, nullable=True)
    effective_date = Column(Date, unique=False, nullable=True)
    start_date = Column(Date, unique=False, nullable=True)
    end_date = Column(Date, unique=False, nullable=False)
    description = Column(Text, unique=False, nullable=True)
    account_id = Column(UUID(as_uuid=True), nullable=True)
    subsidiary_id = Column(UUID(as_uuid=True), nullable=True)
    skills = Column(ARRAY(String(128)), nullable=True)


class Account(Base):
    __tablename__ = 'account'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    account_id = Column(String(50), unique=False, nullable=False)
    account_name = Column(String(50), unique=False, nullable=False)


class CandidateCDPstatus(Base):
    __tablename__ = 'candidate_cdp_status'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), unique=False, nullable=False)
    role_id = Column(String(50), unique=False, nullable=False)
    cdp_status = Column(String(50), unique=True, nullable=True)


class CandidateApplicationCustom(Base):
    __tablename__ = 'candidate_application_custom'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), unique=False, nullable=False)
    job_id = Column(String(50), unique=False, nullable=False)
    release_date = Column(Date, unique=False, nullable=True)
    rejected_date = Column(Date, unique=False, nullable=True)
    rejected = Column(String(50), nullable=True)
    application_status = Column(String(50), unique=False, nullable=True)
    iwo_status = Column(String(50), unique=False, nullable=True)
    reason = Column(String(128), unique=False, nullable=True)
    additional_comment = Column(String(5000), unique=False, nullable=True)
    applied_on = Column(DateTime(timezone=False), default=datetime.now(pytz.timezone('Asia/Kolkata')), nullable=False)
    change_in_iwo = Column(Boolean, default=None, nullable=True)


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
    grp_sbu_id = Column(String(50), nullable=True)
    candidate_id = Column(String(50), nullable=True)


class VirtusaGroupSbu(Base):
    __tablename__ = 'group_sbu'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    group_sbu_id = Column(String(255), unique=False, nullable=False)
    group_sbu_name = Column(String(255), nullable=False)


class ProjectCandidate(Base):
    __tablename__ = 'project_candidate'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), nullable=False)
    project_name = Column(String(100), nullable=False)
    project_id = Column(String(50), nullable=False)
    assignment_start_date = Column(Date, nullable=False)
    assignment_end_date = Column(Date, nullable=False)
    responsibilities = Column(Text(), nullable=True)
    is_current_employee = Column(Boolean, nullable=True)
    skills = Column(ARRAY(String(128)), nullable=False)
    role_id = Column(UUID(as_uuid=True), nullable=True)
    account_id = Column(UUID(as_uuid=True), nullable=True)
    allocation_percentage = Column(Integer, nullable=True)
    members = Column(ARRAY(String(128)), nullable=True)
    parsed_role_name = Column(String(200), nullable=True)
    cand_proj_id = Column(String(100), nullable=True)


class VirtusaProjects(Base):
    __tablename__ = 'project_custom'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    project_id = Column(String(255), unique=False, nullable=False)
    project_manager_id = Column(ARRAY(String(128)), nullable=True)


class VirtusaCandidateAllocation(Base):
    __tablename__ = 'candidate_allocation'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    candidate_id = Column(String(50), unique=False, nullable=False)
    has_active_allocation = Column(Boolean, nullable=True)
    has_future_allocation = Column(Boolean, nullable=True)
    is_virtual_bench = Column(Boolean, nullable=True)
    is_rotation_eligible = Column(Boolean, nullable=True)
