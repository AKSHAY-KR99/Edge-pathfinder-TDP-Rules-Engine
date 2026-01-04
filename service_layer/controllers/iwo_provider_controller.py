# Copyright (C) 2020 EdGE Networks Private Limited - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential, no part of this file may be replicated in any form
import json
from typing import Dict

from sqlalchemy import and_

from infrastructure.sql.pathfinder.tables import CandidateApplicationCustom
from sqlalchemy.orm import scoped_session

class IwoProviderController:

    def __init__(self, db_session, elastic):
        from app import app
        self.custom_timeout = app.config['REQUESTS_CUSTOM_TIMEOUT']
        self._requests = app.config['REQUESTS'].req
        self.db_session = scoped_session(db_session)
        self.elastic = elastic

    def job_notification(self, data: Dict[str, any], provider: Dict, tenant_id: str) -> Dict[str, any]:
        try:
            if provider is None or provider is False:
                return {'status': True, 'message': "No need to publish"}

            release_date = None
            print(">>\treading from CandidateApplicationCustom")
            application: CandidateApplicationCustom = self.db_session.query(CandidateApplicationCustom).filter(
                and_(
                    CandidateApplicationCustom.candidate_id == data["candidate_id"],
                    CandidateApplicationCustom.job_id == data["job_id"],
                    CandidateApplicationCustom.application_status == 'approved'
                )
            ).first()
            print(">>\tread")
            if application is not None:
                release_date = application.release_date

            token = provider['token']
            job_notification_url = provider['job_notification_url']
            headers = {
                'Content-Type': 'application/json',
                'X-Services-Token': token,
                'X-Access-Token': token,
                'TENANT-ID': tenant_id
            }
            payload = {
                "job_id": data["job_id"],
                "candidate_id": data["candidate_id"],
                "application_status": data["application_status"],
                "applied_on": data["applied_on"],
                "release_date": str(release_date)
            }

            print("Job Notification push details:{}--{}".format(payload['candidate_id'], payload['job_id']))
            response = self._requests.post(
                url=job_notification_url,
                data=json.dumps(payload),
                headers=headers,
                timeout=self.custom_timeout
            )
            print("Job Notification push details resp:{}--{}--{}".format(payload['candidate_id'], payload['job_id'], response.json()["msg"]))
            resp = response.json()

            print(resp)
            message = resp.get('show_msg') if resp.get('show_msg', None) else resp.get('msg')
            if response.status_code == 200:
                return {'status': True, 'message': message}
            else:
                return {'status': False, 'message': message, 'code': response.status_code}
        except Exception as ex:

            return {'status': False, 'message': ex, 'code': 5000}

    def express_interest(self, data: Dict[str, any], provider: Dict, tenant_id: str) -> Dict[str, any]:
        try:
            if provider is None or provider is False:
                return {'status': True, 'message': "No need to publish"}

            token = provider['token']
            express_interest_url = provider['express_interest_url']
            headers = {
                'Content-Type': 'application/json',
                'X-Services-Token': token,
                'X-Access-Token': token,
                'TENANT-ID': tenant_id
            }
            payload = {
                "candidate_id": data["candidate_id"],
                "role_id": data["role_id"],
                "role_name": data["role_name"]
            }

            response = self._requests.post(
                url=express_interest_url,
                data=json.dumps(payload),
                headers=headers,
                timeout=self.custom_timeout
            )
            if response.status_code == 200:
                return {'status': True, 'message': response.json()["msg"]}
            else:
                return {'status': False, 'message': response.json()["msg"], 'code': response.status_code}

        except Exception as ex:
            return {'status': False, 'message': ex, 'code': 5000}
