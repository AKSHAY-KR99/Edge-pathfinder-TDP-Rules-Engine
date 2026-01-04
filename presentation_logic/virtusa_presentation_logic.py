import pandas as pd

from datetime import date
from elasticsearch7 import Elasticsearch

#Candidate query
candidate_query = {'query': {'term': {
                            'candidate_id': ''}
                    }}

class VIRTUSAPresentationLogic:
    def __init__(self, es, postgres, mongo, redis):
        pg_conn = self._postgres_conn(postgres) if postgres else {}
        es_conn = self._es_conn(es) if es else {}
        mongo_conn = self._mongo_conn(mongo) if mongo else {}
        redis_conn = self._redis_conn(redis) if redis else {}

    def _postgres_conn(self, postgres):
        pass

    def _es_conn(self, es):
        return Elasticsearch(hosts=host)

    def _mongo_conn(self, mongo):
        pass

    def _redis_conn(self, redis):
        pass

    def scroll(index, body, scroll, size, **kw):
        page = self.es_conn.search(index=index, body=body, scroll=scroll, size=size, **kw)
        scroll_id = page['_scroll_id']
        hits = page['hits']['hits']
        while len(hits):
            yield hits
            page = es.scroll(scroll_id=scroll_id, scroll=scroll)
            scroll_id = page['_scroll_id']
            hits = page['hits']['hits']

    def candidate_check(self, candidate):
        if isinstance(candidate, str):
            candidate_query['query']['term']['candidate_id'] = candidate
            candidate_info = self.es_conn.search(index='pathfinder_virtusa_candidate_index',
                                        query=candidate_query)

        if isinstance(candidate, dict):
            candidate_info = candidate

        employee_status = candidate_info['_source'].get('deployment_status',"")
        employee_billable_status = candidate_info['_source'].get('billable_flag','')
        if employee_status.lower() == 'active' and employee_billable_status:
            return True, candidate_info

        return False, candidate_info

    def get_candidate_allocation_percentage(self, candidate_info):
        project_candidate_constructs = candidate_info['_source']['project_candidate']
        employee_constructs = pd.DataFrame(project_candidate_constructs)
        employee_projects = candidate_info['_source']['projects']
        allocation_target = candidate_info['_source']['allocation_target']

        current_date = date.today().strftime('%Y-%m-%d')

        #Get all allocation percentage combinations
        construct_combinations, projects_initial_start_date, projects_final_end_date = self._combinations(candidate_info, employee_constructs, employee_projects)

        #Get Employee remaining percentage combinations
        construct_combinations = self._candidate_allocation_percentage(construct_combinations, allocation_target)

        return construct_combinations, projects_initial_start_date, projects_final_end_date

        #Get the current allocation percentage
        #Logic: construct end_date should be morethan current date
        #employee_constructs = employee_constructs[employee_constructs['end_date']>=current_date
        #remaining_allocation_percentage = int(candidate_info['_source']['allocation_target']) - int(employee_constructs['allocation_percentage'].sum())
        #return remaining_allocation_percentage

    def _candidate_allocation_percentage(self, construct_combinations, allocation_target):
        for combination in construct_combinations:
            remaining_employee_allocation_percentage = int(allocation_target) - int(combination['allocation_percentage'])
            combination['employee_remaining_percentage'] = remaining_employee_allocation_percentage
            combination[remaining_employee_allocation_percentage] = combination['allocation_dates']

        return construct_combinations

    def _combinations(self, candidate_info, employee_constructs, projects):
        '''
        To make combinations of employee allocation percentages
        Ex:{'st':'1/1/2022', 'et':'31/1/2022', 'allocation':20%},
        {'st':'1/2/2022','et':'12/31/2022', 'allocation':60%}

        We can make combination. this will help to check any overlap happened or not
        '''
        combinations = []
        #sort the records and get the initial start_date
        project_candidate = candidate_info['_source']['project_candidate']
        sorted_employee_constructs = sorted(project_candidate, key=lambda project_candidate: project_candidate['start_date'])
        sorted_employee_constructs_end_date = sorted(project_candidate, key=lambda project_candidate: project_candidate['end_date'])

        #Sum the construct and prepare a combination allocations for employee
        projects_initial_start_date = sorted_employee_constructs[0]['start_date']
        projects_final_end_date = sorted_employee_constructs_end_date[-1]['end_date']

        for construct in project_candidate:
            date_range = pd.date_range(construct['start_date'], construct['end_date']).strftime('%Y-%m-%d').tolist()
            for construct_1 in project_candidate:
                combination = {}
                #Skip the above contruct record
                if construct==construct_1:
                    st_date = construct['start_date']
                    ed_date = construct['end_date']
                    combination[st_date + ':' + ed_date] = construct['allocation_percentage']
                    combination['allocation_dates'] = st_date + ':' + ed_date
                    combination['construct_start_date'] = construct['start_date']
                    combination['construct_end_date'] = construct['end_date']
                    combination['allocation_percentage'] = construct['allocation_percentage']
                    combinations.append(combination)
                    continue

                date_range_1 = pd.date_range(construct_1['start_date'], construct_1['end_date']).strftime('%Y-%m-%d').tolist()
                common_dates = set(date_range).intersection(set(date_range_1))
                common_dates = list(common_dates)
                if len(common_dates)>=1:
                    st_date = common_dates[0]
                    ed_date = common_dates[-1]
                    construct_1['allocation_percentage'] = int(construct_1['allocation_percentage'])
                    combination['construct_start_date'] = construct_1['start_date']
                    combination['construct_end_date'] = construct_1['end_date']
                    sum_percentage = construct['allocation_percentage'] + construct_1['allocation_percentage']
                    combination[st_date + ':' + ed_date] = sum_percentage
                    combination['allocation_dates'] = st_date + ':' + ed_date
                    combination['allocation_percentage'] = sum_percentage

                    combination['construct_start_date'] = construct['start_date']
                    combination['construct_end_date'] = construct['end_date']
                    combination['construct_1_start_date'] = construct_1['start_date']
                    combination['construct_1_end_date'] = construct_1['end_date']

                    combinations.append(combination)

        return combinations, projects_initial_start_date, projects_final_end_date

    def run_and_store_cache(self):
        pass

    def demand_construct(self, demand, employee_constructs,
            projects_initial_start_date, projects_final_end_date,
            emp_allocation_target):
        demand_constructs = demand['_source']['constructs']
        demand_constructs = pd.DataFrame(demand_constructs)
        demand_constructs = demand_constructs.sort_values('startDate')

        demand_alloc_percent = demand_constructs.iloc[0]['allocPercentage']
        demand_construct_initial_st_date = demand_constructs.iloc[0]['startDate']
        demand_construct_final_ed_date = demand_constructs.iloc[0]['endDate']

        can_apply_in_constructs = []
        for e_construct in employee_constructs:
            e_alloc_percent = e_construct['allocation_percentage']
            e_alloc_st_date, e_alloc_ed_date = e_construct['allocation_dates'].split(':')
            employee_remaining_percentage = e_construct['employee_remaining_percentage']

            if int(demand_alloc_percent) <= employee_remaining_percentage and e_alloc_st_date <= demand_construct_initial_st_date <= e_alloc_ed_date:
                # and e_alloc_ed_date >= demand_construct_final_ed_date:
                            #print( demand['_source']['job_id'])
                            #print('We can show this as demand to the candidate')
                            return 'Applicable'

            if int(demand_alloc_percent) <= int(emp_allocation_target) and demand_construct_initial_st_date>=projects_final_end_date:
                #print( demand['_source']['job_id'])
                #print('We can show this as demand to the candidate')
                return 'Applicable'

            if int(demand_alloc_percent) <= int(emp_allocation_target) and \
                    (demand_construct_final_ed_date < e_alloc_st_date or
                     demand_construct_initial_st_date > e_alloc_ed_date):
                can_apply_in_constructs.append(True)

        if len(can_apply_in_constructs) == len(employee_constructs):
            return 'Applicable'



    def presentation_logic(self, candidate, demands=None):
        '''
        This is the main logic
        '''

        #Temp fields
        #candidate['_source']['deployment_status'] = 'ACTIVE'
        #candidate['_source']['cwl'] = None
        #candidate['_source']['billable_flag'] = True
        #candidate['_source']['allocation_target'] = 100

        #Step - 1: Check the candidate has below values to run the logic
        #Employee billable = 'YES', Employee statue='Active'
        #Q:--Do we have to consider Employee Allocation % also as a check?
        valid_check, candidate_info = self.candidate_check(candidate)
        allocation_target = candidate['_source'].get('allocation_target',"")

        #Step - 2:
        #Q:--is there any possibility the employess constructs is empty?if yes,
        #then we have to show case all jobs.
        #Q:-- is there any possibility to come the gap b/w two constructs
        #Ex: construct1: {'st':'2021-01-01', 'et':'2021-03-14'}, construct2:{'st':'2021-04-01', 'et':'2021-07-15'}
        if valid_check:
            existing_allocation_details, projects_initial_start_date, projects_final_end_date= self.get_candidate_allocation_percentage(candidate_info)

            final_results = {}

            for demand in demands:
                try:
                    job_id = demand['_source']['job_id']
                    status = self.demand_construct(demand,
                            existing_allocation_details,
                            projects_initial_start_date,
                            projects_final_end_date,
                            allocation_target)
                    final_results.setdefault(job_id, status)
                except:
                    print(job_id)
                    final_results.setdefault(job_id, None)

            return final_results

            #Get the demands and run the allocation logic
            #for hits in scroll('pathfinder_virtusa_job_index_tokenized', {"query": {"match_all": {}}}, '2m', 1000):
            #    for hit in json.dumps(hits):
            #        # Do a better approach 
            #        demand_constructs(hit, existing_allocation_details)

        return {'msg': 'Employee valid check failed', 'success': True}

#obj = VIRTUSAPresentationLogic()
#obj.presentation_logic()
