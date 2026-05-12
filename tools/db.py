import os
import firebase_admin
from firebase_admin import credentials, firestore

if not firebase_admin._apps:
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    options = {"projectId": project_id} if project_id else {}
    firebase_admin.initialize_app(credentials.ApplicationDefault(), options)

db = firestore.client()
