from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    experience_level: str = raw_data.experience_level
    selected_domains: str = raw_data.selected_domains
    subscription_tier: str = raw_data.subscription_tier
    streak_count: Union[int, float] = raw_data.streak_count
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
        "experience_level": experience_level,
        "selected_domains": selected_domains,
        "subscription_tier": subscription_tier,
        "last_active_date_dt": last_active_date_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSswMDAwNkBub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiMGM0YzlkZjUwMjEzNGMzMTg0NzdkMTFmYjAwZjRmZjQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiMGM0YzlkZjUwMjEzNGMzMTg0NzdkMTFmYjAwZjRmZjQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE1OTE4ODUsICJleHBpcnlfdGltZSI6IDE3ODE1OTE4ODV98Xwd8ckFv1X9QrsyPWP8uCq4P95oY67Z1gIrXC1PxS8GGJ0qZVcAGachL3F9Rd4sq7oiruE5g5fAOq2vKt2QAw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_9ed5340a30fd47d991e830dc1f4c665d",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.Questions)

    questions_all = query.all()
    questions_all = (
        [new_data.to_dict() for new_data in questions_all]
        if questions_all
        else questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_all": questions_all},
    }
    return res


async def get_mock_interview_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.MockInterviewSessions)

    mock_interview_sessions_all = query.all()
    mock_interview_sessions_all = (
        [new_data.to_dict() for new_data in mock_interview_sessions_all]
        if mock_interview_sessions_all
        else mock_interview_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_all": mock_interview_sessions_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """HUFg9uddVEPBWobHTUb-lbvx1NWUpUN3Llc17a7znW8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_coding_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.CodingChallenges)

    coding_challenges_all = query.all()
    coding_challenges_all = (
        [new_data.to_dict() for new_data in coding_challenges_all]
        if coding_challenges_all
        else coding_challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coding_challenges_all": coding_challenges_all},
    }
    return res


async def get_coding_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CodingChallenges)
    query = query.filter(and_(models.CodingChallenges.id == id))

    coding_challenges_one = query.first()

    coding_challenges_one = (
        (
            coding_challenges_one.to_dict()
            if hasattr(coding_challenges_one, "to_dict")
            else vars(coding_challenges_one)
        )
        if coding_challenges_one
        else coding_challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coding_challenges_one": coding_challenges_one},
    }
    return res


async def post_coding_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostCodingChallenges,
):
    title: str = raw_data.title
    description: str = raw_data.description
    domain: str = raw_data.domain
    difficulty: str = raw_data.difficulty
    starter_code: str = raw_data.starter_code
    test_cases: str = raw_data.test_cases
    expected_output: str = raw_data.expected_output
    experience_level: str = raw_data.experience_level
    hints: str = raw_data.hints
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "hints": hints,
        "title": title,
        "domain": domain,
        "difficulty": difficulty,
        "test_cases": test_cases,
        "description": description,
        "starter_code": starter_code,
        "created_at_dt": created_at_dt,
        "expected_output": expected_output,
        "experience_level": experience_level,
    }
    new_coding_challenges = models.CodingChallenges(**record_to_be_added)
    db.add(new_coding_challenges)
    db.commit()
    db.refresh(new_coding_challenges)
    coding_challenges_inserted_record = new_coding_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "coding_challenges_inserted_record": coding_challenges_inserted_record
        },
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """HUFg9uddVEPBWobHTUb-lbvx1NWUpUN3Llc17a7znW8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """HUFg9uddVEPBWobHTUb-lbvx1NWUpUN3Llc17a7znW8=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_company_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanyQuestions)

    company_questions_all = query.all()
    company_questions_all = (
        [new_data.to_dict() for new_data in company_questions_all]
        if company_questions_all
        else company_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_all": company_questions_all},
    }
    return res


async def get_company_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyQuestions)
    query = query.filter(and_(models.CompanyQuestions.id == id))

    company_questions_one = query.first()

    company_questions_one = (
        (
            company_questions_one.to_dict()
            if hasattr(company_questions_one, "to_dict")
            else vars(company_questions_one)
        )
        if company_questions_one
        else company_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_one": company_questions_one},
    }
    return res


async def get_company_prep(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanyPrep)

    company_prep_all = query.all()
    company_prep_all = (
        [new_data.to_dict() for new_data in company_prep_all]
        if company_prep_all
        else company_prep_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_prep_all": company_prep_all},
    }
    return res


async def get_company_prep_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyPrep)
    query = query.filter(and_(models.CompanyPrep.id == id))

    company_prep_one = query.first()

    company_prep_one = (
        (
            company_prep_one.to_dict()
            if hasattr(company_prep_one, "to_dict")
            else vars(company_prep_one)
        )
        if company_prep_one
        else company_prep_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_prep_one": company_prep_one},
    }
    return res


async def post_company_prep(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanyPrep,
):
    company_name: str = raw_data.company_name
    industry: str = raw_data.industry
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "industry": industry,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
    }
    new_company_prep = models.CompanyPrep(**record_to_be_added)
    db.add(new_company_prep)
    db.commit()
    db.refresh(new_company_prep)
    company_prep_inserted_record = new_company_prep.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_prep_inserted_record": company_prep_inserted_record},
    }
    return res


async def put_company_prep_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanyPrepId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    industry: str = raw_data.industry
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CompanyPrep)
    query = query.filter(and_(models.CompanyPrep.id == id))
    company_prep_edited_record = query.first()

    if company_prep_edited_record:
        for key, value in {
            "id": id,
            "industry": industry,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(company_prep_edited_record, key, value)

        db.commit()

        db.refresh(company_prep_edited_record)

        company_prep_edited_record = (
            company_prep_edited_record.to_dict()
            if hasattr(company_prep_edited_record, "to_dict")
            else vars(company_prep_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_prep_edited_record": company_prep_edited_record},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    theme: str = raw_data.theme
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "theme": theme,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notifications_enabled": notifications_enabled,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    theme: str = raw_data.theme
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notifications_enabled": notifications_enabled,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    tier: str = raw_data.tier
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tier": tier,
        "user_id": user_id,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    tier: str = raw_data.tier
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "tier": tier,
            "user_id": user_id,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
    }
    return res


async def get_user_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProgress)

    user_progress_all = query.all()
    user_progress_all = (
        [new_data.to_dict() for new_data in user_progress_all]
        if user_progress_all
        else user_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_all": user_progress_all},
    }
    return res


async def get_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    user_progress_one = query.first()

    user_progress_one = (
        (
            user_progress_one.to_dict()
            if hasattr(user_progress_one, "to_dict")
            else vars(user_progress_one)
        )
        if user_progress_one
        else user_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_one": user_progress_one},
    }
    return res


async def post_user_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProgress,
):
    user_id: Union[int, float] = raw_data.user_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    status: str = raw_data.status
    score: Union[int, float] = raw_data.score
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "status": status,
        "user_id": user_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "created_at_dt": created_at_dt,
        "time_spent_seconds": time_spent_seconds,
    }
    new_user_progress = models.UserProgress(**record_to_be_added)
    db.add(new_user_progress)
    db.commit()
    db.refresh(new_user_progress)
    user_progress_inserted_record = new_user_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_inserted_record": user_progress_inserted_record},
    }
    return res


async def put_user_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProgressId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    status: str = raw_data.status
    score: Union[int, float] = raw_data.score
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))
    user_progress_edited_record = query.first()

    if user_progress_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "status": status,
            "user_id": user_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "created_at_dt": created_at_dt,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(user_progress_edited_record, key, value)

        db.commit()

        db.refresh(user_progress_edited_record)

        user_progress_edited_record = (
            user_progress_edited_record.to_dict()
            if hasattr(user_progress_edited_record, "to_dict")
            else vars(user_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_edited_record": user_progress_edited_record},
    }
    return res


async def delete_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_progress_deleted = record_to_delete.to_dict()
    else:
        user_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_deleted": user_progress_deleted},
    }
    return res


async def get_daily_quizzes(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyQuizzes)

    daily_quizzes_all = query.all()
    daily_quizzes_all = (
        [new_data.to_dict() for new_data in daily_quizzes_all]
        if daily_quizzes_all
        else daily_quizzes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_quizzes_all": daily_quizzes_all},
    }
    return res


async def get_daily_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyQuizzes)
    query = query.filter(and_(models.DailyQuizzes.id == id))

    daily_quizzes_one = query.first()

    daily_quizzes_one = (
        (
            daily_quizzes_one.to_dict()
            if hasattr(daily_quizzes_one, "to_dict")
            else vars(daily_quizzes_one)
        )
        if daily_quizzes_one
        else daily_quizzes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_quizzes_one": daily_quizzes_one},
    }
    return res


async def post_daily_quizzes(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyQuizzes,
):
    user_id: Union[int, float] = raw_data.user_id
    quiz_date_dt: str = convert_to_datetime(raw_data.quiz_date_dt)
    score: Union[int, float] = raw_data.score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "user_id": user_id,
        "quiz_date_dt": quiz_date_dt,
        "created_at_dt": created_at_dt,
    }
    new_daily_quizzes = models.DailyQuizzes(**record_to_be_added)
    db.add(new_daily_quizzes)
    db.commit()
    db.refresh(new_daily_quizzes)
    daily_quizzes_inserted_record = new_daily_quizzes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_quizzes_inserted_record": daily_quizzes_inserted_record},
    }
    return res


async def put_daily_quizzes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyQuizzesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    quiz_date_dt: str = convert_to_datetime(raw_data.quiz_date_dt)
    score: Union[int, float] = raw_data.score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyQuizzes)
    query = query.filter(and_(models.DailyQuizzes.id == id))
    daily_quizzes_edited_record = query.first()

    if daily_quizzes_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "user_id": user_id,
            "quiz_date_dt": quiz_date_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(daily_quizzes_edited_record, key, value)

        db.commit()

        db.refresh(daily_quizzes_edited_record)

        daily_quizzes_edited_record = (
            daily_quizzes_edited_record.to_dict()
            if hasattr(daily_quizzes_edited_record, "to_dict")
            else vars(daily_quizzes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_quizzes_edited_record": daily_quizzes_edited_record},
    }
    return res


async def get_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    questions_one = query.first()

    questions_one = (
        (
            questions_one.to_dict()
            if hasattr(questions_one, "to_dict")
            else vars(questions_one)
        )
        if questions_one
        else questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_one": questions_one},
    }
    return res


async def post_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestions,
):
    domain: str = raw_data.domain
    experience_level: str = raw_data.experience_level
    question_text: str = raw_data.question_text
    answer_text: str = raw_data.answer_text
    key_points: str = raw_data.key_points
    difficulty: str = raw_data.difficulty
    question_type: str = raw_data.question_type
    company_tag: str = raw_data.company_tag
    is_ai_generated: Union[int, float] = raw_data.is_ai_generated
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "domain": domain,
        "difficulty": difficulty,
        "key_points": key_points,
        "answer_text": answer_text,
        "company_tag": company_tag,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "question_type": question_type,
        "is_ai_generated": is_ai_generated,
        "experience_level": experience_level,
    }
    new_questions = models.Questions(**record_to_be_added)
    db.add(new_questions)
    db.commit()
    db.refresh(new_questions)
    questions_inserted_record = new_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_inserted_record": questions_inserted_record},
    }
    return res


async def put_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionsId,
):
    id: str = raw_data.id
    domain: str = raw_data.domain
    experience_level: str = raw_data.experience_level
    question_text: str = raw_data.question_text
    answer_text: str = raw_data.answer_text
    key_points: str = raw_data.key_points
    difficulty: str = raw_data.difficulty
    question_type: str = raw_data.question_type
    company_tag: str = raw_data.company_tag
    is_ai_generated: Union[int, float] = raw_data.is_ai_generated
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))
    questions_edited_record = query.first()

    if questions_edited_record:
        for key, value in {
            "id": id,
            "domain": domain,
            "difficulty": difficulty,
            "key_points": key_points,
            "answer_text": answer_text,
            "company_tag": company_tag,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "question_type": question_type,
            "is_ai_generated": is_ai_generated,
            "experience_level": experience_level,
        }.items():
            setattr(questions_edited_record, key, value)

        db.commit()

        db.refresh(questions_edited_record)

        questions_edited_record = (
            questions_edited_record.to_dict()
            if hasattr(questions_edited_record, "to_dict")
            else vars(questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_edited_record": questions_edited_record},
    }
    return res


async def delete_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        questions_deleted = record_to_delete.to_dict()
    else:
        questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_deleted": questions_deleted},
    }
    return res


async def post_company_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanyQuestions,
):
    company_prep_id: Union[int, float] = raw_data.company_prep_id
    question_id: Union[int, float] = raw_data.question_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "added_at_dt": added_at_dt,
        "question_id": question_id,
        "company_prep_id": company_prep_id,
    }
    new_company_questions = models.CompanyQuestions(**record_to_be_added)
    db.add(new_company_questions)
    db.commit()
    db.refresh(new_company_questions)
    company_questions_inserted_record = new_company_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "company_questions_inserted_record": company_questions_inserted_record
        },
    }
    return res


async def put_company_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanyQuestionsId,
):
    id: str = raw_data.id
    company_prep_id: Union[int, float] = raw_data.company_prep_id
    question_id: Union[int, float] = raw_data.question_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.CompanyQuestions)
    query = query.filter(and_(models.CompanyQuestions.id == id))
    company_questions_edited_record = query.first()

    if company_questions_edited_record:
        for key, value in {
            "id": id,
            "added_at_dt": added_at_dt,
            "question_id": question_id,
            "company_prep_id": company_prep_id,
        }.items():
            setattr(company_questions_edited_record, key, value)

        db.commit()

        db.refresh(company_questions_edited_record)

        company_questions_edited_record = (
            company_questions_edited_record.to_dict()
            if hasattr(company_questions_edited_record, "to_dict")
            else vars(company_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_edited_record": company_questions_edited_record},
    }
    return res


async def delete_company_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyQuestions)
    query = query.filter(and_(models.CompanyQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        company_questions_deleted = record_to_delete.to_dict()
    else:
        company_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_deleted": company_questions_deleted},
    }
    return res


async def delete_company_prep_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyPrep)
    query = query.filter(and_(models.CompanyPrep.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        company_prep_deleted = record_to_delete.to_dict()
    else:
        company_prep_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_prep_deleted": company_prep_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def delete_daily_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyQuizzes)
    query = query.filter(and_(models.DailyQuizzes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_quizzes_deleted = record_to_delete.to_dict()
    else:
        daily_quizzes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_quizzes_deleted": daily_quizzes_deleted},
    }
    return res


async def put_coding_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCodingChallengesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    domain: str = raw_data.domain
    difficulty: str = raw_data.difficulty
    starter_code: str = raw_data.starter_code
    test_cases: str = raw_data.test_cases
    expected_output: str = raw_data.expected_output
    experience_level: str = raw_data.experience_level
    hints: str = raw_data.hints
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CodingChallenges)
    query = query.filter(and_(models.CodingChallenges.id == id))
    coding_challenges_edited_record = query.first()

    if coding_challenges_edited_record:
        for key, value in {
            "id": id,
            "hints": hints,
            "title": title,
            "domain": domain,
            "difficulty": difficulty,
            "test_cases": test_cases,
            "description": description,
            "starter_code": starter_code,
            "created_at_dt": created_at_dt,
            "expected_output": expected_output,
            "experience_level": experience_level,
        }.items():
            setattr(coding_challenges_edited_record, key, value)

        db.commit()

        db.refresh(coding_challenges_edited_record)

        coding_challenges_edited_record = (
            coding_challenges_edited_record.to_dict()
            if hasattr(coding_challenges_edited_record, "to_dict")
            else vars(coding_challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coding_challenges_edited_record": coding_challenges_edited_record},
    }
    return res


async def delete_coding_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CodingChallenges)
    query = query.filter(and_(models.CodingChallenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        coding_challenges_deleted = record_to_delete.to_dict()
    else:
        coding_challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"coding_challenges_deleted": coding_challenges_deleted},
    }
    return res


async def get_resumes(
    request: Request,
    db: Session,
):

    query = db.query(models.Resumes)

    resumes_all = query.all()
    resumes_all = (
        [new_data.to_dict() for new_data in resumes_all] if resumes_all else resumes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resumes_all": resumes_all},
    }
    return res


async def get_resumes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Resumes)
    query = query.filter(and_(models.Resumes.id == id))

    resumes_one = query.first()

    resumes_one = (
        (
            resumes_one.to_dict()
            if hasattr(resumes_one, "to_dict")
            else vars(resumes_one)
        )
        if resumes_one
        else resumes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resumes_one": resumes_one},
    }
    return res


async def post_resumes(
    request: Request,
    db: Session,
    raw_data: schemas.PostResumes,
):
    user_id: Union[int, float] = raw_data.user_id
    file_url: str = raw_data.file_url
    parsed_text: str = raw_data.parsed_text
    ats_score: Union[int, float] = raw_data.ats_score
    keyword_gaps: str = raw_data.keyword_gaps
    ai_suggestions: str = raw_data.ai_suggestions
    target_job_description: str = raw_data.target_job_description
    analyzed_at_dt: str = convert_to_datetime(raw_data.analyzed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "file_url": file_url,
        "ats_score": ats_score,
        "parsed_text": parsed_text,
        "keyword_gaps": keyword_gaps,
        "created_at_dt": created_at_dt,
        "ai_suggestions": ai_suggestions,
        "analyzed_at_dt": analyzed_at_dt,
        "target_job_description": target_job_description,
    }
    new_resumes = models.Resumes(**record_to_be_added)
    db.add(new_resumes)
    db.commit()
    db.refresh(new_resumes)
    resumes_inserted_record = new_resumes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resumes_inserted_record": resumes_inserted_record},
    }
    return res


async def put_resumes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutResumesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    file_url: str = raw_data.file_url
    parsed_text: str = raw_data.parsed_text
    ats_score: Union[int, float] = raw_data.ats_score
    keyword_gaps: str = raw_data.keyword_gaps
    ai_suggestions: str = raw_data.ai_suggestions
    target_job_description: str = raw_data.target_job_description
    analyzed_at_dt: str = convert_to_datetime(raw_data.analyzed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Resumes)
    query = query.filter(and_(models.Resumes.id == id))
    resumes_edited_record = query.first()

    if resumes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "file_url": file_url,
            "ats_score": ats_score,
            "parsed_text": parsed_text,
            "keyword_gaps": keyword_gaps,
            "created_at_dt": created_at_dt,
            "ai_suggestions": ai_suggestions,
            "analyzed_at_dt": analyzed_at_dt,
            "target_job_description": target_job_description,
        }.items():
            setattr(resumes_edited_record, key, value)

        db.commit()

        db.refresh(resumes_edited_record)

        resumes_edited_record = (
            resumes_edited_record.to_dict()
            if hasattr(resumes_edited_record, "to_dict")
            else vars(resumes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resumes_edited_record": resumes_edited_record},
    }
    return res


async def delete_resumes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Resumes)
    query = query.filter(and_(models.Resumes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        resumes_deleted = record_to_delete.to_dict()
    else:
        resumes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resumes_deleted": resumes_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    experience_level: str = raw_data.experience_level
    selected_domains: str = raw_data.selected_domains
    subscription_tier: str = raw_data.subscription_tier
    streak_count: Union[int, float] = raw_data.streak_count
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
            "experience_level": experience_level,
            "selected_domains": selected_domains,
            "subscription_tier": subscription_tier,
            "last_active_date_dt": last_active_date_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    mock_interview_sessions_one = query.first()

    mock_interview_sessions_one = (
        (
            mock_interview_sessions_one.to_dict()
            if hasattr(mock_interview_sessions_one, "to_dict")
            else vars(mock_interview_sessions_one)
        )
        if mock_interview_sessions_one
        else mock_interview_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_one": mock_interview_sessions_one},
    }
    return res


async def post_mock_interview_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockInterviewSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_mode: str = raw_data.session_mode
    domain_focus: str = raw_data.domain_focus
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    overall_score: Union[int, float] = raw_data.overall_score
    accuracy_score: Union[int, float] = raw_data.accuracy_score
    communication_score: Union[int, float] = raw_data.communication_score
    completeness_score: Union[int, float] = raw_data.completeness_score
    transcript: str = raw_data.transcript
    ai_feedback: str = raw_data.ai_feedback
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "transcript": transcript,
        "ai_feedback": ai_feedback,
        "domain_focus": domain_focus,
        "session_mode": session_mode,
        "created_at_dt": created_at_dt,
        "overall_score": overall_score,
        "accuracy_score": accuracy_score,
        "duration_minutes": duration_minutes,
        "completeness_score": completeness_score,
        "communication_score": communication_score,
    }
    new_mock_interview_sessions = models.MockInterviewSessions(**record_to_be_added)
    db.add(new_mock_interview_sessions)
    db.commit()
    db.refresh(new_mock_interview_sessions)
    mock_interview_sessions_inserted_record = new_mock_interview_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_inserted_record": mock_interview_sessions_inserted_record
        },
    }
    return res


async def put_mock_interview_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockInterviewSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_mode: str = raw_data.session_mode
    domain_focus: str = raw_data.domain_focus
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    overall_score: Union[int, float] = raw_data.overall_score
    accuracy_score: Union[int, float] = raw_data.accuracy_score
    communication_score: Union[int, float] = raw_data.communication_score
    completeness_score: Union[int, float] = raw_data.completeness_score
    transcript: str = raw_data.transcript
    ai_feedback: str = raw_data.ai_feedback
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))
    mock_interview_sessions_edited_record = query.first()

    if mock_interview_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "transcript": transcript,
            "ai_feedback": ai_feedback,
            "domain_focus": domain_focus,
            "session_mode": session_mode,
            "created_at_dt": created_at_dt,
            "overall_score": overall_score,
            "accuracy_score": accuracy_score,
            "duration_minutes": duration_minutes,
            "completeness_score": completeness_score,
            "communication_score": communication_score,
        }.items():
            setattr(mock_interview_sessions_edited_record, key, value)

        db.commit()

        db.refresh(mock_interview_sessions_edited_record)

        mock_interview_sessions_edited_record = (
            mock_interview_sessions_edited_record.to_dict()
            if hasattr(mock_interview_sessions_edited_record, "to_dict")
            else vars(mock_interview_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_edited_record": mock_interview_sessions_edited_record
        },
    }
    return res


async def delete_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_interview_sessions_deleted = record_to_delete.to_dict()
    else:
        mock_interview_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_deleted": mock_interview_sessions_deleted},
    }
    return res
