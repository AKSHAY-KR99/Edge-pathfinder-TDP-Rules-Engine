from exception.rule_error import RulesErrorCode, RulesErrorMessage


class RulesException(Exception):
    """
    Rules Exception
    """

    def __init__(self, messages: RulesErrorMessage, code: RulesErrorCode):
        """
        Initilize RulesException.
        Parameters:
            messages: Message of type RulesErrorMessage
            code: Message of type RulesErrorCode
        """
        self.messages = messages.value
        self.code = code.value


class CustomException(Exception):
    """
    Custom Exception
    """
    def __init__(self, messages: str, code: str):
        """
        Initilize CustomException.
        Parameters:
            messages: Error Message.
            code: Error Code.
        """
        self.messages = messages
        self.code = code

