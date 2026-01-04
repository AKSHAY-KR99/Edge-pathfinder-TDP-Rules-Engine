from marshmallow import Schema, fields, validate, post_load


class HCLCandidate(Schema):
    candidate_id = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    first_name = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    last_name = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    deployment_status = fields.String(required=True, allow_none=True)
    current_working_location = fields.String(required=True, allow_none=True)
    role_id = fields.String(required=True, allow_none=True)
    city = fields.String(required=True, allow_none=True)
    country = fields.String(required=True, allow_none=True)
    email = fields.String(required=True, allow_none=True)
    title = fields.String(required=True, allow_none=True)
    date_of_joining = fields.String(required=True, allow_none=True)
    employment_type = fields.String(required=True, allow_none=True)
    total_exp = fields.Integer(required=True, allow_none=True)
    account_id = fields.String(required=False, allow_none=True)
    grade_id = fields.String(required=True, allow_none=True)
    sub_grade = fields.String(required=True, allow_none=True)
    line_manager_id = fields.String(required=True, allow_none=True)
    name = fields.String(required=False, allow_none=True)
    client_id = fields.String(required=True, allow_none=False)
    tenant_id = fields.String(required=True, allow_none=False)
    function = fields.String(required=False, allow_none=True)
    l0_code = fields.String(required=False, allow_none=True)
    l1_code = fields.String(required=False, allow_none=True)
    l2_code = fields.String(required=False, allow_none=True)
    l3_code = fields.String(required=False, allow_none=True)
    cwl_code = fields.String(required=False, allow_none=True)
    cwl_description = fields.String(required=False, allow_none=True)
    cdp_mask = fields.Boolean(required=False, allow_none=True)



class HCLCandidateProject(Schema):
    candidate_id = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    project_id = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    project_name = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    allocation_percentage = fields.Integer(required=True, allow_none=True)
    skills = fields.List(fields.String(validate=validate.Length(min=1)), required=True, allow_none=True)
    responsibilities = fields.String(required=True, allow_none=True)
    is_current_employee = fields.Boolean(required=True, allow_none=True)
    members = fields.List(fields.String(allow_none=True), required=True, allow_none=True)
    assignment_start_date = fields.String(required=True, allow_none=False, validate=validate.Length(min=1))
    assignment_end_date = fields.String(required=True, allow_none=True, validate=validate.Length(min=1))
    role_id = fields.String(required=True, allow_none=True)
    account_id = fields.String(required=True, allow_none=True)
    billing_status = fields.String(required=True, allow_none=True)


class HCLCandidateCDPStatus(Schema):
    candidate_id = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    jbc_completionstats = fields.String(required=True, allow_none=False)
    finalized_skills = fields.String(required=True, allow_none=True)
    cdp_stats = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    finalized_variantrole = fields.String(required=True, allow_none=True)
    finalized_role = fields.String(required=True, allow_none=True)
    stagesubmissiondate = fields.String(required=True, allow_none=True)

    name = fields.String(required=True, allow_none=True)
    skill_type = fields.String(required=True, allow_none=True)
    skill_proficiency = fields.String(required=True, allow_none=True)
    last_used = fields.String(required=True, allow_none=True)
    experience_in_skill = fields.String(required=True, allow_none=True)
    mandatorypanelist_employeecode = fields.String(required=True, allow_none=True)
    proficiency = fields.String(required=True, allow_none=True)
    last_used_month = fields.Integer(required=True, allow_none=True)
    last_used_year = fields.Integer(required=True, allow_none=True)
    experience_in_months = fields.Integer(required=True, allow_none=True)
    experience_in_years = fields.Integer(required=True, allow_none=True)


class HCLCandidateApplication(Schema):
    candidate_id = fields.String(required=True)
    job_id = fields.String(required=True)
    release_date = fields.String(required=False, allow_none=True)
    rejected_date = fields.String(required=False, allow_none=True)
    rejected = fields.Boolean(required=False, allow_none=True)
    application_status = fields.String(required=False, allow_none=True)
    rejection_reason = fields.String(required=False, allow_none=True)
    reason = fields.String(required=False, allow_none=True)
    applied_on = fields.Date(required=False, allow_none=True)
    iwo_status = fields.String(required=False, allow_none=True)
    additional_comment = fields.String(required=False, allow_none=True)
    change_in_iwo = fields.Boolean(required=False, allow_none=True)

    @post_load
    def parse_rejected_to_string(self, data, **kwargs):
        if 'rejected' in data:
            data['rejected'] = str(data['rejected'])
        return data


class HCLJobGradeSchema(Schema):
    entity = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    job_id = fields.String(required=True, allow_none=True)
    job_name = fields.String(required=True, allow_none=True)
    low_band = fields.String(required=True, allow_none=True)
    high_band = fields.String(required=True, allow_none=True)


class HCLJobSubGradeSchema(Schema):
    entity = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    job_id = fields.String(required=True, allow_none=True)
    job_name = fields.String(required=True, allow_none=True)
    low_subband = fields.String(required=True, allow_none=True)
    high_subband = fields.String(required=True, allow_none=True)

class HCLProjectMasterCustom(Schema):
    project_id = fields.String(required=True, allow_none=False)
    project_l0_code = fields.Integer(required=True, allow_none=True)
    project_l1_code = fields.Integer(required=True, allow_none=True)
    project_l2_code = fields.Integer(required=True, allow_none=True)
    project_l3_code = fields.Integer(required=True, allow_none=True)
