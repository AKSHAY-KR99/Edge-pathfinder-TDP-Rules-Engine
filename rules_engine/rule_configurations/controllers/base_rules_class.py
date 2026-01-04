# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

import abc


class BaseRulesClass(abc.ABC):

    @abc.abstractmethod
    def build_query(self) -> dict:
        raise NotImplementedError

    @abc.abstractmethod
    def post_process_results(self, results: dict):
        raise NotImplementedError

    @abc.abstractmethod
    def message_list(self) -> dict:
        raise NotImplementedError
