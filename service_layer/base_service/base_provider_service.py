# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
from abc import abstractmethod
from typing import Dict


class BaseProviderService:

    def job_notification(self, payload, provider: Dict, tenant_id: str):
        return self._job_notification(payload, provider, tenant_id)

    def express_interest(self, payload, provider: Dict, tenant_id: str):
        return self._express_interest(payload, provider, tenant_id)

    @abstractmethod
    def _job_notification(self, payload, provider: Dict, tenant_id: str):
        raise NotImplementedError

    @abstractmethod
    def _express_interest(self, payload, provider: Dict, tenant_id: str):
        raise NotImplementedError

