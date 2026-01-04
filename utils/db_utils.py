from elasticsearch7 import ElasticsearchException
from exception.rules_exception import RulesException
from exception.rule_error import RulesErrorCode, RulesErrorMessage


def delete_record_from_elastic(elastic_obj, elastic_index, query:dict, doc_id: str):
    """
    Delete record from elastic based on a unique identifier
    :param elastic_obj:
    :param elastic_index:
    :param query:
    :param doc_id:
    :return:
    """
    try:
        return elastic_obj.update(index=elastic_index, body=query, doc_type='_doc', id=doc_id, refresh='true')
    except ElasticsearchException as ex:
        print(ex)
        raise RulesException(RulesErrorMessage.CANDIDATE_PROJECT_UPDATE_FAILED_ELASTIC,
                             RulesErrorCode.CANDIDATE_PROJECT_UPDATE_FAILED_ELASTIC)
