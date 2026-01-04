from marshmallow import Schema, fields, validate, post_load


class VirtusaGroupSBU(Schema):
    group_sbu_id = fields.String(required=True, allow_none=False)
    group_sbu_name = fields.String(required=True, allow_none=False)


class VirtusaProjectID(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    project_id = fields.String(required=True, validate=validate.Length(min=1), allow_none=False)
    status = fields.String(required=True, allow_none=True)
    start_date = fields.String(required=True, allow_none=True)
    end_date = fields.String(required=True, allow_none=False)
    account_id = fields.String(required=True, allow_none=True)
    account_name = fields.String(required=False, allow_none=True)
    short_name = fields.String(required=False, allow_none=True)
    cost_center = fields.String(required=False, allow_none=True)
    effective_date = fields.String(required=False, allow_none=True)
    description = fields.String(required=False, allow_none=True)
    subsidiary_id = fields.String(required=False, allow_none=True)
    skills = fields.List(fields.String(validate=validate.Length(min=1)), required=False, allow_none=True)
    project_manager_id = fields.List(fields.String(), required=True, allow_none=False)
