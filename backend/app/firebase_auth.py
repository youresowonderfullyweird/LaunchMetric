"""Verify Firebase ID tokens before allowing access to application APIs."""
import logging
from functools import lru_cache
from fastapi import Header, HTTPException
from app.config import get_settings

@lru_cache
def firebase_app():
    import firebase_admin
    project = get_settings().firebase_project_id
    if not project:
        raise HTTPException(503, 'Firebase project is not configured')
    return firebase_admin.initialize_app(options={'projectId': project})

def current_uid(authorization: str = Header(default='')) -> str:
    if not authorization.startswith('Bearer '):
        raise HTTPException(401, 'Sign in required')
    try:
        from firebase_admin import auth
        app = firebase_app()
        claims = auth.verify_id_token(authorization[7:], app=app, check_revoked=True)
    except ValueError:
        raise HTTPException(401, 'Invalid or expired session')
    except Exception as exc:
        if exc.__class__.__module__.startswith('firebase_admin'):
            from firebase_admin import auth
            if isinstance(exc, (auth.InvalidIdTokenError, auth.ExpiredIdTokenError, auth.RevokedIdTokenError, auth.UserDisabledError)):
                raise HTTPException(401, 'Invalid or expired session')
        logging.getLogger(__name__).error("Firebase verification unavailable: %s", type(exc).__name__)
        raise HTTPException(503, 'Authentication service unavailable; check backend Firebase configuration')
    uid = claims.get('uid')
    if not isinstance(uid, str) or not uid or len(uid) > 128:
        raise HTTPException(401, 'Invalid authentication identity')
    if not claims.get('email_verified'):
        raise HTTPException(403, 'Verify your email before continuing')
    return uid

def projects_for(uid: str):
    from firebase_admin import firestore
    return firestore.client(app=firebase_app()).collection('users').document(uid).collection('projects')
