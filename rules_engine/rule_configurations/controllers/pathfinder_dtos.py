# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from addict import Dict


class PathfinderDtoS:

    def __init__(self, parameters):
        self.parameters = parameters

    def build_query(self):
        """ Add all query specific logic here """
        main_query = Dict()
        main_query.query.bool.must = []
        main_query.query.bool.must.append(self._test_field_query())
        return main_query.to_dict()

    def _test_field_query(self):
        test_field_query = Dict()
        test_field_query.query_string.query = self.parameters['query_params']['test_field']
        test_field_query.query_string.fields = ['custom_fields.test_field']
        return test_field_query
