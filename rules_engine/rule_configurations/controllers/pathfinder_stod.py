from addict import Dict
from datetime import datetime


class PathfinderStoD:

    def __init__(self, parameters, db_session):
        self.parameters = parameters

    def build_query(self):
        """ Add all query specific logic required to filter the results from elastic can be added here """
        main_query = Dict()
        main_query.query.bool.must = []
        main_query.query.bool.must.append(self.get_ids_query())

        return main_query.to_dict()

    def get_ids_query(self):
        ids_query = Dict()
        ids_query.ids = {'values': self.parameters['jobs_list_for_recommendations']}

        return ids_query.to_dict()

    def post_process_results(self, results):
        final_results = []
        applying_jobs = self.parameters['candidate_details']['applying_jobs']
        job_application_status_mapping = {}
        if self.parameters["applications_list"]:
            for each_job in self.parameters['applications_list']:
                job_application_status_mapping[each_job['_source']['job_id']] = each_job['_source'][
                    'application_status']
        for result in results:
            data = result['_source']
            data['can_apply'] = True
            job_id = data['job_id']
            message_list = []
            current_project_assignment_start_date = None
            current_project_assignment_end_date = None

            if len(self.parameters['candidate_details']["projects"])>0:
                for i in self.parameters['candidate_details']["projects"]:
                    if i["is_current_employee"]:
                        current_project_assignment_start_date = i["assignment_start_date"]
                        current_project_assignment_end_date = i["assignment_end_date"]
            try:
                candidate_grade_level = self.parameters['candidate_details']['grade_details']['grade_level']

            except KeyError:
                candidate_grade_level = None

            try:
                job_grade_level = data['grade']['grade_level']
            except KeyError:
                job_grade_level = None

            #if applying_jobs:
            if current_project_assignment_start_date is not None:
                message_list = self.policy2(
                    current_project_assignment_start_date,
                    message_list
                )
            if not message_list:
                if candidate_grade_level is not None and job_grade_level is not None :
                    message_list = self.policy4(
                        self.parameters['candidate_details']['grade_details']['grade_level'],
                        data['grade']['grade_level'],
                        message_list
                    )
            if not message_list:
                if candidate_grade_level is not None and job_grade_level is not None:
                    message_list = self.policy5(
                        candidate_grade_level,
                        data['grade']['grade_level'],
                        message_list
                    )
            if not message_list:
                if current_project_assignment_end_date is not None:
                    message_list = self.policy6(
                        current_project_assignment_end_date,
                        message_list
                    )
            if not message_list:
                if data["start_date"] is not None:
                    message_list = self.policy7(
                        data["start_date"],
                        message_list
                    )
            # if not message_list:
            #     if self.parameters["candidate_details"]["active_job_applications"] is not None:
            #         message_list = self.policy8(
            #             self.parameters["candidate_details"]["active_job_applications"],
            #             message_list
            #         )
                if job_application_status_mapping is not False:
                    if job_id in job_application_status_mapping and job_application_status_mapping[job_id] \
                            in self.policy9():
                        data['can_apply'] = False
                        data['express_interest'] = True
                        message_list.append(self.message_list()["policy9_response"])
                    message_list = self.policy10(
                        self.parameters["candidate_details"]["total_exp"],
                        data["experience_lower"],
                        message_list
                    )
                # else:
                #     data['can_apply'] = False
                #     data['express_interest'] = True
            else:
                data['can_apply'] = False
                data['express_interest'] = True
                # message_list.append(
                #     self.message_list()["policy1_response"]
                # )
            data['messages'] = message_list
            final_results.append(data)

        return {'response': True, 'results': final_results}

    def message_list(self):
        message_list = {
            "policy1_response": "<p>Hi {},<br>Your team member {} has applied for a job. <br><a href={}>Approve</a>" \
                                "<br><a href={}>Reject</a></p>",
            "policy2_response": "You need to be in your current project for at-least 6 months before applying for" \
                                " this role.",
            "policy3_response": "",
            "policy4_response": "Ineligible to apply: Your current grade is above the maximum grade required for the" \
                                "job",
            "policy5_response": "Ineligible to apply: Your current grade is lower than the grade required for this job",
            "policy6_response": "Ineligible to apply: The job starts before your current assignment ending date",
            "policy7_response": "Ineligible to apply: You can apply to this job after {}",
            "policy8_response": "Ineligible to apply: You can only have {} active job applications",
            "policy9_response": "Ineligible to apply: Your previous application to this job has been unsuccessful",
            "policy10_response": "Ineligible to apply: You do not meet the required experience range for this job"

        }
        return message_list

    def policy2(self, candidate_assignment_start_date, message_list):
        # candidate latest project start date should be 6 months from current day
        if candidate_assignment_start_date is not None:
            assignment_start_date = datetime.strptime(candidate_assignment_start_date, '%Y-%m-%d').date()
            current_date = datetime.date(datetime.now())
            if (current_date - assignment_start_date).days / 30 <= 6:
                message_list.append(self.message_list()["policy2_response"])
        else:
            message_list.append(self.message_list()["policy2_response"])
        return message_list

    def policy3(self):
        pass

    def policy4(self, candidate_grade, job_grade, message_list):
        # job grade is not less than the candidate current grade - 1
        if job_grade < (candidate_grade - 1):
            message_list.append(self.message_list()["policy4_response"])
        return message_list

    def policy5(self, candidate_grade, job_grade, message_list):
        # job grade is not more than candidate current grade + 1
        if job_grade > (candidate_grade + 1):
            message_list.append(self.message_list()["policy5_response"])
        return message_list

    def policy6(self, candidate_assignment_end_date, message_list):
        # candidate assignment end date is not greater than or equal to 30 days
        if candidate_assignment_end_date is not None:
            current_date = datetime.today()
            assignment_ending_date = datetime.strptime(candidate_assignment_end_date, '%Y-%m-%d')
            check_date = (current_date - assignment_ending_date).days
            if check_date >= 30:
                message_list.append(self.message_list()["policy6_response"])
        return message_list

    def policy7(self, job_start_date, message_list):
        # Job start date - current date days is not less then or equal to 10 days.
        if job_start_date is not None:
            job_start_date = datetime.strptime(job_start_date, '%Y-%m-%d')
            current_date = datetime.today()
            check_date = (current_date - job_start_date).days
            if check_date <= 10:
                message_list.append(
                    self.message_list()["policy7_response"].format(check_date)
                )
        return message_list

    def policy8(self, candidate_active_job_applications, message_list):
        # the total number of active job applications is not greater then 10
        if candidate_active_job_applications >= 10:
            message_list.append(
                self.message_list()["policy8_response"]
            )
        return message_list

    def policy9(self):
        #  candidate should not be re-apply for previously rejected job
        return ['rejected']

    def policy10(self, candidate_experience, job_experience_required, message_list):
        # candidate experience is not less than or equal to requirement of job lowest experience
        if int(candidate_experience) <= job_experience_required:
            message_list.append(self.message_list()["policy10_response"])
        return message_list
