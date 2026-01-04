from marshmallow import Schema, fields


class PathfinderCandidate(Schema):

    candidate_id = fields.String(required=True)
    test_field = fields.String(required=True)
