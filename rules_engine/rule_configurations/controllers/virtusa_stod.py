from addict import Dict
from rules_engine.rule_configurations.controllers.base_rules_class import BaseRulesClass
from utils.rule_execution_util import get_job_ids_query, get_candidate_project_details
from data_management.management_controllers.virtusa_candidate_management import VirtusaCandidateManagement
from sqlalchemy.orm import scoped_session
import pandas as pd
import numpy as np
from datetime import date, datetime

from presentation_logic.virtusa_presentation_logic import VIRTUSAPresentationLogic


class VirtusaStoD(BaseRulesClass):

    def __init__(self, parameters, db_session):
        self.parameters = parameters
        self.db_session = scoped_session(db_session)

        self.presentation_logic = VIRTUSAPresentationLogic(None, None, None, None)

    def _candidate_deployment_status(self):
        '''
        Identify the candidate allocation status
        allocation diff = 100 (Fully on Bench)
        allocation diff = 0 (completely allocated)
        allocation diff = some value (partial bench)
        allocation diff = -100 (completely allocated. Some times allocation_target is 0. sum of current constructs value is +ve)
        allocation diff = -99 to -1 (Partial bench. Some times allocation_target is 0. sum of current constructs value is +ve)
        '''
        candidate_info = self.parameters['candidate_details']
        project_candidate_constructs = candidate_info.get('project_candidate')
        employee_constructs = future_construct = pd.DataFrame(project_candidate_constructs)
        future_construct_data = []
        allocation_target = candidate_info.get('allocation_target')

        current_date = date.today().strftime('%Y-%m-%d')
        # Get the current allocation percentage
        # Logic: construct end_date should be more than current date
        remaining_allocation_percentage = 0
        least_end_date = ''
        coming_to_bench_days = 0
        try:
            if 'end_date' in employee_constructs.columns and 'start_date' in employee_constructs.columns:
                employee_constructs = employee_constructs[
                    (employee_constructs.get('end_date') >= current_date) &
                    (current_date >= employee_constructs.get('start_date'))
                ]
                future_construct = future_construct[future_construct.get('start_date') > current_date]
                remaining_allocation_percentage = int(candidate_info['allocation_target']) - int(employee_constructs['allocation_percentage'].sum())
                # least_end_date is used to calculate the 30days logic
                if not future_construct.empty:
                    future_construct_data = future_construct.to_dict('records')[0]
                if not employee_constructs.empty:
                    latest_end_date = employee_constructs.to_dict('records')
                    least_end_date = min(latest_end_date, key=lambda x:x['end_date'])['end_date']
                    days = datetime.strptime(least_end_date, "%Y-%m-%d").date() - date.today()
                    coming_to_bench_days = days.days
                    return remaining_allocation_percentage, least_end_date, coming_to_bench_days, future_construct_data, candidate_info['billable_flag']
                else:
                    return 0, '', 0, future_construct_data, candidate_info['billable_flag']

        except Exception as e:
            pass
        return remaining_allocation_percentage, least_end_date, coming_to_bench_days, future_construct_data, candidate_info['billable_flag']

    def _set_candidate_appl_params(self, data, presentation_message_list, can_apply, can_interest, key):
        presentation_message_list.append(self.message_list()[key])
        data['can_apply'] = can_apply
        data['express_interest'] = can_interest
        data['messages'] = presentation_message_list

    def post_process_results(self, results: list):
        final_results = []
        message_list = []
        rotation_eligible = None
        has_active_allocation = True
        is_virtual_bench = False
        current_date = date.today().strftime('%Y-%m-%d')

        # Get the candidate allocation status
        remaining_allocation_per, least_end_date, coming_to_bench_days, future_allocation, billable_flag = self._candidate_deployment_status()
        candidate_id = self.parameters['candidate_details']['candidate_id']

        # Run the presentation logic when candidate is not new
        presentation_results = {}
        if self.parameters['candidate_details'].get('project_candidate'):
            presentation_results = self.run_presentation_logic(results)

        # Find if candidate is eligible to apply for job on running the rotation rule
        db_obj = VirtusaCandidateManagement(self.db_session, {})
        candidate_allocation_details = db_obj.get_candidate_allocation_details(candidate_id)
        # TODO: the below commented out code will be removed after change in business logic to use flags is complete
        # if candidate_project_details:
        #   message_list = self.rotation_eligibility(candidate_project_details, candidate_id, db_obj, message_list)
        if candidate_allocation_details:
            message_list = self.rotation_eligibility_by_flag(candidate_allocation_details, message_list)
            rotation_eligible = True if not message_list else False
            has_active_allocation = candidate_allocation_details.has_active_allocation
            is_virtual_bench = candidate_allocation_details.is_virtual_bench
            has_future_allocation = candidate_allocation_details.has_future_allocation

        for result in results:
            presentation_message_list = []
            data = result['_source']
            data['can_apply'] = True
            data['express_interest'] = False
            data['messages'] = []
            job_id = data['job_id']

            # taking job constructs
            job_construct = {}
            if ('start_date' in data) and ('end_date' in data) and ('job_allocation_percent' in data):
                constructs = data.get('constructs', [])
                job_construct['startDate'] = data.get('start_date')
                job_construct['endDate'] = data.get('end_date')
                job_construct['allocPercentage'] = data.get('job_allocation_percent')
                for construct in constructs:
                    if construct['endDate'] > current_date:
                        job_construct['allocPercentage'] = construct.get('allocPercentage', 100)
            # Consider as a new user if no constructs available
            if not self.parameters['candidate_details'].get('project_candidate'):
                final_results.append(data)
                continue
            # Fully on Bench(30 days check not needed because allocation is 0%)
            # if remaining_allocation_per == 100:
            if not has_active_allocation:
                if presentation_results.get('msg') or presentation_results.get(job_id) is None:
                    self._set_candidate_appl_params(data, presentation_message_list, False, False,
                                                    '100_percent_allocation_failure')

            # Complete allocation(30 days check applicable becasue allocation is 100)
            if not rotation_eligible:
                if (remaining_allocation_per == 0 or remaining_allocation_per == -100) and coming_to_bench_days > 30:
                    data['can_apply'] = False
                    # show msg
                    self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                    'rotation_eligible_failure')
                    self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                    'partial_allocation_failure')
                    if presentation_results.get('msg') or presentation_results.get(job_id) is None:
                        self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                        '100_percent_allocation_failure')

                # if (remaining_allocation_per == 0 or remaining_allocation_per==-100) and coming_to_bench_days<=30:
                if (remaining_allocation_per == 0 or remaining_allocation_per == -100) and is_virtual_bench:
                    if len(message_list) > 0:
                        if presentation_results.get('msg') or presentation_results.get(job_id) is None:
                            self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                            'rotation_eligible_failure')
                            self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                            '100_percent_allocation_failure')

                    if len(message_list) == 0:
                        data['can_apply'] = True

            else:
                if remaining_allocation_per == 0 or remaining_allocation_per == -100:
                    if len(message_list) > 0:
                        if presentation_results.get('msg') or presentation_results.get(job_id) is None:
                            self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                            '100_percent_allocation_failure')

                    if len(message_list) == 0:
                        data['can_apply'] = True

            # Partially Bench(30 days check not needed becasue allocation is partial)
            if -100 < remaining_allocation_per < 0 or 0 < remaining_allocation_per < 100:
                if len(message_list) > 0:
                    if presentation_results.get('msg') or presentation_results.get(job_id) is None:
                        self._set_candidate_appl_params(data, presentation_message_list, False, True,
                                                        'rotation_eligible_failure')
                        self._set_candidate_appl_params(data, presentation_message_list, False, False,
                                                        'partial_allocation_failure')

                if len(message_list) == 0:
                    data['can_apply'] = True

            # Checking job is allow to apply
            data['can_apply'] = True
            if job_construct and billable_flag:
                if future_allocation and has_future_allocation:
                    data['can_apply'] = self.demand_availability_future_allocation(
                        job_construct, future_allocation)
                if has_active_allocation and not is_virtual_bench:
                    if remaining_allocation_per == 0 or remaining_allocation_per < int(
                            job_construct['allocPercentage']):
                        data['can_apply'] = False
                    elif remaining_allocation_per >= int(job_construct['allocPercentage']):
                        data['can_apply'] = True
                        if future_allocation and has_future_allocation:
                            data['can_apply'] = self.demand_availability_future_allocation(
                                job_construct, future_allocation)
            if not billable_flag:
                data['can_apply'] = False
            if rotation_eligible:
                data['can_apply'] = True
            final_results.append(data)

        return {'response': True, 'results': final_results}

    def message_list(self) -> dict:
        """Method contains mapping related eligibility criteria for a candidate"""
        message_list = {
            'two_years_in_current_account': 'Why can I not Apply: '
                                            'Ineligible to apply: You have not completed 24 months '
                                            'within the current account.',
            'rotation_eligible_failure': 'Why can I  not Apply: '
                                          'Ineligible to apply: You are not rotation eligible',
            'presnetation_logic_failure': 'Why can I not Apply: '
                                            'Ineligible to apply: Presentation Logic not applicable',
            '100_percent_allocation_failure': 'Why can I not Apply: '
                                            'Ineligible to apply: You are not an available or existing bench employee',
            'partial_allocation_failure': 'Why can I not Apply: '
                                            'Ineligible to apply:  You would not be released to bench '
                                            'within the next 30 days'
        }
        return message_list

    def rotation_eligibility(self, candidate_project_details, candidate_id, db_obj, message_list):
        """
        Apply the rotation rule to identify if candidate can apply for jobs
        :param candidate_project_details:
        :param candidate_id:
        :param db_obj:
        :param message_list:
        :return:
        """
        try:
            candidate_projects_df = pd.DataFrame(candidate_project_details)
            project_locations, project_account_ids, acc_details = db_obj.get_project_details_for_project\
                (candidate_id, candidate_project_details)
            project_locations_df = pd.DataFrame()
            project_acc_ids_df = pd.DataFrame()
            acc_details_df = pd.DataFrame()

            if project_locations:
                project_locations_df = pd.DataFrame(project_locations)
            if project_account_ids:
                project_acc_ids_df = pd.DataFrame(project_account_ids)
            if acc_details:
                acc_details_df = pd.DataFrame(acc_details)

            proj_acc_df = project_locations_df.merge(project_acc_ids_df, on='project_id'). \
                merge(candidate_projects_df, on='project_id')
            proj_allocation_df = proj_acc_df.merge(acc_details_df, on='account_id', how='left')
            proj_allocation_df.drop_duplicates(inplace=True)
            # sort projects in descending to get data based on most recent allocation
            proj_allocation_df = proj_allocation_df.sort_values('assignment_start_date', ascending=False)
            proj_allocation_df['assignment_end_date'] = pd.to_datetime(proj_allocation_df['assignment_end_date'],
                                                                       format='%Y-%m-%d')
            proj_allocation_df['assignment_start_date'] = pd.to_datetime(proj_allocation_df['assignment_start_date'],
                                                                         format='%Y-%m-%d')
            # Compute the difference in months between allocation start and end date
            proj_allocation_df['assignment_in_months'] = (
                    (proj_allocation_df.assignment_end_date - proj_allocation_df.assignment_start_date)
                    / np.timedelta64(1, 'M'))+1
            proj_allocation_df['assignment_in_months'] = proj_allocation_df['assignment_in_months'].astype(int)
            most_recent_allocation = proj_allocation_df.iloc[0]
            recent_acc_name = most_recent_allocation['account_name']
            recent_proj_location = most_recent_allocation['project_location']

            if recent_acc_name and recent_proj_location:
                grouped_df = proj_allocation_df.groupby(
                    ['account_name', 'project_location'], as_index=False)[['assignment_in_months']].sum()

                # query to identify most recent allocation
                most_recent_allocation_query = 'account_name=="{}" & project_location=="{}"'.\
                    format(recent_acc_name, recent_proj_location)

                months_in_current_account = grouped_df.query(most_recent_allocation_query)['assignment_in_months'].iloc[0]
                # candidate cannot apply for any jobs if below check is valid
                if months_in_current_account < 24:
                    print('Candidate has not completed 24 months in the current account')
                    message_list.append(self.message_list()['two_years_in_current_account'])
                    return message_list
        except Exception as e:
            message_list = []
        return message_list

    def rotation_eligibility_by_flag(self, candidate_allocation, message_list):
        """
        Use the boolean rotation eligibility flag to determine if candidate is
        rotation eligible or not
        :return:
        """
        if candidate_allocation:
            if not candidate_allocation.is_rotation_eligible:
                print('Candidate has not completed 24 months in the current account')
                message_list.append(self.message_list()['two_years_in_current_account'])
                return message_list
            return message_list

    def build_query(self) -> dict:
        """ All query specific logic required to filter the results from elastic can be added here """
        main_query = Dict()
        main_query.query.bool.must = []
        main_query.query.bool.must.append(get_job_ids_query(self.parameters['jobs_list_for_recommendations']))
        return main_query.to_dict()

    def run_presentation_logic(self, demands):
        candidate_info = {}
        candidate_info['_source'] = self.parameters['candidate_details']
        return self.presentation_logic.presentation_logic(candidate_info, demands)

    def demand_availability_future_allocation(self, job_construct, future_allocation):
        """
        Method for returning a demand available for apply w.r.t future allocation
        """
        if (job_construct['startDate'] <= future_allocation['start_date'] <= job_construct['endDate']) or \
                (job_construct['startDate'] <= future_allocation['end_date'] <= job_construct['endDate']) or \
                (future_allocation['start_date'] <= job_construct['startDate'] <= future_allocation['end_date']) or \
                (future_allocation['start_date'] <= job_construct['endDate'] <= future_allocation['end_date']):
            return False
        return True


