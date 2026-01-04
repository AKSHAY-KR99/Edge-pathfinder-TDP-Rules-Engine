from addict import Dict
from datetime import datetime
from rules_engine.rule_configurations.controllers.base_rules_class import BaseRulesClass

from data_management.management_controllers.hcl_candidate_management import HCLCandidateManagement
from sqlalchemy.orm import scoped_session

#Confiure the sub band map value. Facing issues If anyone change the values in
#the sub grade tables
SUB_BAND_MAPPING = {
                    'E0':1, 'E0.1': 1, 'E0.2': 2, 'E0.3': 2,
                    'E1': 3, 'E1.1':3, 'E1.2': 4,
                    'E2': 5, 'E2.1': 5, 'E2.2': 6, 'E2.3': 6,
                    'E3': 7, 'E3.1':7, 'E3.2':8,
                    'E4': 9, 'E4.1':9, 'E4.2': 10,
                    'E5':11, 'E5.1': 11, 'E5.2': 12,
                    'E6':13, 'E6.1':13, 'E6.2': 14
                    }

class HclStoD(BaseRulesClass):

    def __init__(self, parameters, db_session):
        self.parameters = parameters
        self.db_session = scoped_session(db_session)

    def build_query(self):
        """ Add all query specific logic required to filter the results from elastic can be added here """
        main_query = Dict()
        main_query.query.bool.must = []
        main_query.query.bool.must.append(self.get_ids_query())
        # if self.parameters['candidate_details']['bu'] == 'Apps & SI':
        #     specific_bu = self.specific_bu_rule(self.specific_bu_list())
        #     main_query.query.bool.must.append(specific_bu)
        return main_query.to_dict()

    def get_project_codes(self, assigned_project_list):
        hcl_obj = HCLCandidateManagement(self.db_session, {})
        assigned_projects_code = set()
        for p in assigned_project_list:
            if p.get('is_company_project', False):
                assigned_projects_code.add(p['project_id'])

        project_codes = hcl_obj.upsert_project_master_custom({'project_ids':list(assigned_projects_code)}, flag=1)

        return project_codes

    def post_process_results(self, results):
        """ All rules which require messages to be returned to the end user can be added here """
        final_results = []
        applying_jobs = self.parameters['candidate_details']['applying_jobs']
        job_application_status_mapping = {}
        if self.parameters['applications_list']:
            for each_job in self.parameters['applications_list']:
                job_application_status_mapping[each_job['_source']['job_id']] = each_job['_source']['application_status']

        if "update_time" in self.parameters['candidate_details'].keys():
            self.parameters['candidate_details']['update_time'] = str(
                 datetime.strptime(str(self.parameters['candidate_details']['update_time']).split('T')[0],"%Y-%m-%d"))
        else:
            self.parameters['candidate_details']['update_time']= None

        eighteen_months_message_list = []
        # comment 18 months logic until we test
        if self.parameters['candidate_details'].get('deployment_status') not in ('AAFD', 'AFD', 'AFD-Regular', 'AAFD Released by PM'):
           project_code_list = self.get_project_codes(self.parameters['candidate_details']['projects'])
           self.eighteen_months_assignment_status(
               self.parameters['candidate_details']['projects'],
               project_code_list,
               eighteen_months_message_list
           )

        print("eighteen_months_message_list", eighteen_months_message_list)

        for result in results:
            data = result['_source']
            data['can_apply'] = True
            job_id = data['job_id']
            #print(job_id, data.get('sub_grade'))
            # try:
            #     self.parameters['candidate_details']['update_time'] = str(datetime.strptime(str(self.parameters['candidate_details']['update_time']).split('+')[0],"%Y-%m-%dT%H:%M:%S"))
            # except ValueError:
            #     self.parameters['candidate_details']['update_time'] = str(
            #         datetime.strptime(str(self.parameters['candidate_details']['update_time']).split('T')[0],
            #                           "%Y-%m-%d"))
            message_list = [] + eighteen_months_message_list
            if self.parameters['candidate_details']['update_time'] is not None:
                message_list = self.profile_skill_update(
                    self.parameters['candidate_details']['update_time'],
                    message_list
                )

            #Check 3 months logic
            if not self.on_bench_employee_rule(self.parameters['candidate_details'].get('billing_status'),self.parameters['candidate_details'].get('deployment_status')):
                if len(self.parameters['rejected_list_by_lm']['hits']['hits']) >=1:
                    message_list = self.check_3_months_reject(self.parameters['rejected_list_by_lm']['hits']['hits'][0]['_source'], message_list)

            #if not message_list:
            if self.parameters['candidate_details'].get('sub_grade_details', {}).get('sub_grade_code', None) is not None:
                #if self.parameters['candidate_details'].get('billing_status') is not None and self.parameters['candidate_details'].get('deployment_status') is not None:
                    #bench_info = self.on_bench_employee_rule(self.parameters['candidate_details'].get('billing_status'),self.parameters['candidate_details'].get('deployment_status'))
                    #if not bench_info:
                if self.parameters['candidate_details'].get('grade_details', {}).get('grade_code', '') not in self.exempted_grades():
                    if isinstance(data.get('sub_grade'), dict):
                        if data.get('sub_grade',{}).get('sub_grade_code',None) is not None and\
                            data.get('sub_grade',{}).get('sub_grade_code','') in SUB_BAND_MAPPING:
                            #print(data['sub_grade']['sub_grade_code'], data['job_id'], SUB_BAND_MAPPING[data['sub_grade']['sub_grade_code']])
                            message_list = self.grade_rule(
                                SUB_BAND_MAPPING[self.parameters['candidate_details']['sub_grade_details']['sub_grade_code']],
                                SUB_BAND_MAPPING[data['sub_grade']['sub_grade_code']],
                                message_list
                            )

            #if not message_list:
            if self.parameters['candidate_details']['update_time'] is not None:
                message_list = self.profile_update(self.parameters['candidate_details']['update_time'],
                                                   message_list)

            #if not message_list:
            if self.parameters['candidate_details'].get('assignment_start_date') is not None and \
                    self.parameters['candidate_details'].get('deployment_status') is not None:
                message_list = self.eighteen_month_in_current_bu(
                    self.parameters['candidate_details']['assignment_start_date'],
                    self.parameters['candidate_details']['deployment_status'],
                    message_list
                )

           # if self.parameters['candidate_details']['assignment_start_date'] is not None and \
           #         self.parameters['candidate_details']['current_working_loc'] is not None and data['location']['country'] is not None:
           #     message_list = self.onsite_application_rule(
           #         self.parameters['candidate_details']['current_working_loc'],
           #         data['location']['country'],
           #         self.parameters['candidate_details']['assignment_start_date'],
           #         message_list
           #     )


            #if not message_list:
            if job_application_status_mapping is not False:
                if job_id in job_application_status_mapping and job_application_status_mapping[job_id] \
                        in self.non_eligible_status():
                    data['can_apply'] = False
                    data['express_interest'] = True

                # if not applying_jobs:
                #     data['can_apply'] = False
                #     data['express_interest'] = True
            #else:
            if len(message_list) > 0:
                data['can_apply'] = False
                data['express_interest'] = True

            data['messages'] = message_list
            final_results.append(data)

        return {'response': True, 'results': final_results}

    def message_list(self):
        """ This method will have all the messages to be configured for the application. """
        message_list = {
            'grade_low': 'Why can I not Apply: Ineligible to apply: Your current band is above the maximum band required for the job',
            'grade_high': 'Why can I not Apply: Ineligible to apply: Your current band is lower than the band required for this job',
            'skills_not_updated': 'Why can I not Apply: Ineligible to apply: You have not updated your skills within the last 6 months! Please update your skills to apply to this job.',
            'onsite_opportunity': 'Why can I not Apply: Ineligible to apply: You are not eligible to apply to another onsite opportunity before cooling period of 2 months.',
            'eighteen_month_in_current_bu': 'Why can I not Apply: Ineligible to apply: You have not complete 18 months in current business unit.',
            'profile_not_updated': 'Why can I not Apply: Ineligible to apply: You have not updated your profile within the last 6 months! Please update your profile to apply to this job.',
            'three_months_check':'Why can I not Apply: You are not eligible to apply for next 3 months since your RM has rejected your application'
        }
        return message_list

    # Abstracted Rule Functions
    def check_3_months_reject(self, rejected_data, message_list):
        if rejected_data['rejected']:
            current_date = datetime.today().strftime('%Y-%m-%d')
            rejected_date = rejected_data['rejected_date']

            current_date = datetime.strptime(current_date, '%Y-%m-%d')
            rejected_date = datetime.strptime(rejected_date, '%Y-%m-%d')

            res = (current_date.year - rejected_date.year) * 12 + (current_date.month - rejected_date.month)
            if int(res) <= 3:
                message_list.append(self.message_list()['three_months_check'])

        return message_list

    def grade_rule(self, candidate_grade_level, demand_grade_level, message_list):
        candidate_grade_level = int(candidate_grade_level)
        demand_grade_level = int(demand_grade_level)
        if demand_grade_level < (candidate_grade_level - 2):
            message_list.append(self.message_list()['grade_low'])
        if demand_grade_level > (candidate_grade_level + 1):
            message_list.append(self.message_list()['grade_high'])
        return message_list

    def specific_bu_rule(self, bu_list: list):
        specific_bu_query = Dict()
        specific_bu_query.simple_query_string.query = ' OR '.join(bu_list)
        specific_bu_query.simple_query_string.fields = ['bu_id']
        return specific_bu_query

    def exempted_grades(self):
        return ['Geo Management']

    def specific_bu_list(self):
        return ['Apps & SI', 'Infra']

    def profile_skill_update(self, last_update_date, message_list):
        last_update_day = datetime.strptime(last_update_date, "%Y-%m-%d %H:%M:%S")
        to_day = datetime.today()
        skills_last_update = (to_day.year - last_update_day.year) * 12 + to_day.month - last_update_day.month
        if skills_last_update > 6:
            message_list.append(self.message_list()['skills_not_updated'])
        return message_list

    def non_eligible_status(self):
        return ['rejected']

    def get_ids_query(self):
        ids_query = Dict()
        ids_query.ids = {'values': self.parameters['jobs_list_for_recommendations']}
        return ids_query.to_dict()

    def onsite_application_rule(self, employee_cwl, employee_proposed_job_loc,
                                emp_current_proj_assign_date, message_list):
        today = datetime.today()
        employee_current_project_assignment_date = datetime.strptime(emp_current_proj_assign_date, "%Y-%m-%d %H:%M:%S")
        current_tenure = (today.year - employee_current_project_assignment_date.year) * 12 + today.month - employee_current_project_assignment_date.month
        if employee_proposed_job_loc.lower() == "usa" and employee_cwl.lower() == "india":
            if current_tenure > 2:
                message_list.append(self.message_list()['onsite_opportunity'])
        return message_list

    def on_bench_employee_rule(self, billing_status, deployment_status):
        if billing_status == "Non Billable" or deployment_status in ("AAFD", "AFD", "AFD-Regular", "AAFD Released by PM"):
            return True

#    def eighteen_month_in_current_bu(self, emp_current_proj_assign_date, deployment_status, message_list):
#        today = datetime.today()
#        employee_current_project_assignment_date = datetime.strptime(emp_current_proj_assign_date, "%Y-%m-%d")
#        current_tenure = (today.year - employee_current_project_assignment_date.year) * 12 + today.month - employee_current_project_assignment_date.month
#        if current_tenure < 18 and deployment_status not in ('AAFD', 'AFD'):
#            message_list.append(self.message_list()['eighteen_month_in_current_bu'])
#        return message_list

    def profile_update(self, last_update_date, message_list):
        last_update_day = datetime.strptime(last_update_date, "%Y-%m-%d %H:%M:%S")
        to_day = datetime.today()
        profile_update_difference = (to_day.year - last_update_day.year) * 12 + to_day.month - last_update_day.month
        if profile_update_difference > 6:
            message_list.append(self.message_list()['profile_not_updated'])
        return message_list

    def eighteen_months_assignment_status(self, project_assignation_data, projects_list, message_list):
        from datetime import date
        from dateutil.relativedelta import relativedelta
        import pandas as pd
        import numpy as np

        eighteen_months = date.today() + relativedelta(months=-18)
        eighteen_months_assigned_projects = []
        print(eighteen_months.strftime('%Y-%m-%d'))

        assigned_projects = pd.DataFrame(project_assignation_data)
        project_master_data = pd.DataFrame(projects_list)

        assigned_projects = pd.merge(assigned_projects, project_master_data, on='project_id')

        #Replace None and empty strings with Nan
        assigned_projects.fillna(np.nan, inplace=True)
        assigned_projects.replace('', np.nan, inplace = True)

        #Wtite a logic to remove the remaining codes except L4.
        #Remove the L4 code rows where l4 code is empty/None/nan
        assigned_projects.dropna(subset=['project_l3_code'])

        assigned_projects = assigned_projects.sort_values('assignment_start_date', ascending=False)

        assigned_projects = assigned_projects[assigned_projects['is_company_project']==True]
        eighteen_months_assigned_projects = assigned_projects[assigned_projects['assignment_end_date']>=eighteen_months.strftime('%Y-%m-%d')]

        eighteen_months_assigned_projects = eighteen_months_assigned_projects.sort_values('assignment_start_date')
        print(eighteen_months_assigned_projects)

        assign_project_codes = eighteen_months_assigned_projects['project_l3_code'].to_list()

        #Check the current project b/w todays date.
        today = date.today().strftime('%Y-%m-%d')
        latest_project = eighteen_months_assigned_projects.iloc[-1]

        if eighteen_months_assigned_projects['assignment_start_date'].iloc[0] > eighteen_months.strftime('%Y-%m-%d'):
            print('Initial project assignation date is higher than project end date')
            message_list.append(self.message_list()['eighteen_month_in_current_bu'])
            return message_list

        if latest_project['assignment_start_date'] <= today <= latest_project['assignment_end_date']:
            pass
        else:
            print('This is not a latest project')
            message_list.append(self.message_list()['eighteen_month_in_current_bu'])
            return message_list

        if len(set(assign_project_codes)) > 1:
            print('Identified more than one l4 code')
            message_list.append(self.message_list()['eighteen_month_in_current_bu'])
            return message_list

        #Write a logic to check for the gap b/w projects. The logic will be
        #total dates - project dates If
        #anygap come those guys unavailabe to apply
        assign_st_dates = eighteen_months_assigned_projects['assignment_start_date'].to_list()
        assign_end_dates = eighteen_months_assigned_projects['assignment_end_date'].to_list()
        project_dates = []
        for i in range(0, len(assign_st_dates)):
            st_date = eighteen_months_assigned_projects['assignment_start_date'].iloc[i]
            end_date = eighteen_months_assigned_projects['assignment_end_date'].iloc[i]
            project_dates.extend(pd.date_range(st_date, end_date, freq='d').strftime('%Y-%m-%d').tolist())

        #Consider business dates
        last_18_months_dates = pd.date_range(date.today() + relativedelta(months=-18), date.today(),freq='b').strftime('%Y-%m-%d').tolist()
        if len(set(last_18_months_dates) - set(project_dates)) >= 1:
            print('Gap b/w two projects')
            message_list.append(self.message_list()['eighteen_month_in_current_bu'])
            return message_list

        return message_list

