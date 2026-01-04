# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from typing import Dict

from service_layer.base_service.base_provider_service import BaseProviderService
from service_layer.controllers.iwo_provider_controller import IwoProviderController


class IwoProviderService(BaseProviderService):

    def __init__(self, db_session, elastic):
        self._controller = IwoProviderController(db_session, elastic)

    def _job_notification(self, payload, provider: Dict, tenant_id: str):
        return self._controller.job_notification(payload, provider, tenant_id)

    def _express_interest(self, payload, provider: Dict, tenant_id: str):
        return self._controller.express_interest(payload, provider, tenant_id)
