# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from service_layer.base_service.base_provider_service import BaseProviderService
from service_layer.service_impl.iwo_provider_service import IwoProviderService


class ProviderInterface:

    def __init__(self, db_session, elastic, provider_param='default'):
        self.provider_interface = eval('self.{}_obj(db_session, elastic)'.format(provider_param))

    def default_obj(self, db_session, elastic) -> BaseProviderService:
        return IwoProviderService(db_session, elastic)

