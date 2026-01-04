from addict import Dict


def get_job_ids_query(job_list):
    ids_query = Dict()
    ids_query.ids = {'values': job_list}
    return ids_query.to_dict()


def get_candidate_project_details(assigned_projects: list):
    """
    Fetch all the projects assigned to a candidate
    :param assigned_projects:
    :return:
    """
    assigned_project_details = []
    for project in assigned_projects:
        project_detail = {
            'project_id': project['project_id'],
            'assignment_start_date': project['assignment_start_date'],
            'assignment_end_date': project['assignment_end_date']
        }
        assigned_project_details.append(project_detail)

    return assigned_project_details
