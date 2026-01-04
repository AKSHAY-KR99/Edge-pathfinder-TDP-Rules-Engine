# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form

from marshmallow import ValidationError
from input_reciever.receiver_interface import ReceiverInterface


def check_input_validation(interface_type: str, class_name: str, payload: dict):
    """
    Deprecated: Do not use it. This method is deprecated and will be removed in future version.

    :param interface_type:
    :param class_name:
    :param payload:
    :return:
    """
    try:
        schema = ReceiverInterface(interface_type, class_name).receiver
        data = schema.load(payload)
    except ValidationError as err:
        return {'response': False, 'msg': err.messages}
    return {'response': True, 'data': data}


def validate_payload(interface_type: str, class_name: str, payload: dict):
    try:
        schema = ReceiverInterface(interface_type, class_name).receiver
        return schema.load(payload)
    except ValidationError as err:
        raise err
