from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CodingChallenges(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    domain: Optional[str]=None
    difficulty: Optional[str]=None
    starter_code: Optional[str]=None
    test_cases: Optional[str]=None
    expected_output: Optional[str]=None
    experience_level: Optional[str]=None
    hints: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCodingChallenges(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    domain: Optional[str]=None
    difficulty: Optional[str]=None
    starter_code: Optional[str]=None
    test_cases: Optional[str]=None
    expected_output: Optional[str]=None
    experience_level: Optional[str]=None
    hints: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CompanyPrep(BaseModel):
    company_name: str
    industry: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCompanyPrep(BaseModel):
    company_name: str
    industry: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CompanyQuestions(BaseModel):
    company_prep_id: int
    question_id: int
    added_at_dt: Optional[Any]=None


class ReadCompanyQuestions(BaseModel):
    company_prep_id: int
    question_id: int
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyQuizzes(BaseModel):
    user_id: int
    quiz_date_dt: Any
    score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDailyQuizzes(BaseModel):
    user_id: int
    quiz_date_dt: Any
    score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockInterviewSessions(BaseModel):
    user_id: int
    session_mode: Optional[str]=None
    domain_focus: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    overall_score: Optional[Union[int, float]]=None
    accuracy_score: Optional[Union[int, float]]=None
    communication_score: Optional[Union[int, float]]=None
    completeness_score: Optional[Union[int, float]]=None
    transcript: Optional[str]=None
    ai_feedback: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadMockInterviewSessions(BaseModel):
    user_id: int
    session_mode: Optional[str]=None
    domain_focus: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    overall_score: Optional[Union[int, float]]=None
    accuracy_score: Optional[Union[int, float]]=None
    communication_score: Optional[Union[int, float]]=None
    completeness_score: Optional[Union[int, float]]=None
    transcript: Optional[str]=None
    ai_feedback: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Questions(BaseModel):
    domain: Optional[str]=None
    experience_level: Optional[str]=None
    question_text: str
    answer_text: Optional[str]=None
    key_points: Optional[str]=None
    difficulty: Optional[str]=None
    question_type: Optional[str]=None
    company_tag: Optional[str]=None
    is_ai_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadQuestions(BaseModel):
    domain: Optional[str]=None
    experience_level: Optional[str]=None
    question_text: str
    answer_text: Optional[str]=None
    key_points: Optional[str]=None
    difficulty: Optional[str]=None
    question_type: Optional[str]=None
    company_tag: Optional[str]=None
    is_ai_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Resumes(BaseModel):
    user_id: int
    file_url: Optional[str]=None
    parsed_text: Optional[str]=None
    ats_score: Optional[Union[int, float]]=None
    keyword_gaps: Optional[str]=None
    ai_suggestions: Optional[str]=None
    target_job_description: Optional[str]=None
    analyzed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadResumes(BaseModel):
    user_id: int
    file_url: Optional[str]=None
    parsed_text: Optional[str]=None
    ats_score: Optional[Union[int, float]]=None
    keyword_gaps: Optional[str]=None
    ai_suggestions: Optional[str]=None
    target_job_description: Optional[str]=None
    analyzed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    user_id: int
    tier: str
    start_date_dt: Any
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptions(BaseModel):
    user_id: int
    tier: str
    start_date_dt: Any
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProgress(BaseModel):
    user_id: int
    entity_type: str
    entity_id: int
    status: str
    score: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserProgress(BaseModel):
    user_id: int
    entity_type: str
    entity_id: int
    status: str
    score: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    theme: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserSettings(BaseModel):
    user_id: int
    theme: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    experience_level: Optional[str]=None
    selected_domains: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    experience_level: Optional[str]=None
    selected_domains: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    experience_level: Optional[str]=None
    selected_domains: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCodingChallenges(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    domain: Optional[str]=None
    difficulty: Optional[str]=None
    starter_code: Optional[str]=None
    test_cases: Optional[str]=None
    expected_output: Optional[str]=None
    experience_level: Optional[str]=None
    hints: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCompanyPrep(BaseModel):
    company_name: str = Field(..., max_length=255)
    industry: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanyPrepId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=255)
    industry: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: int = Field(...)
    theme: Optional[str]=None
    notifications_enabled: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    theme: Optional[str]=None
    notifications_enabled: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptions(BaseModel):
    user_id: int = Field(...)
    tier: str = Field(..., max_length=20)
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    tier: str = Field(..., max_length=20)
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProgress(BaseModel):
    user_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=20)
    entity_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    score: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=20)
    entity_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    score: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyQuizzes(BaseModel):
    user_id: Union[int, float] = Field(...)
    quiz_date_dt: str = Field(..., max_length=100)
    score: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyQuizzesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    quiz_date_dt: str = Field(..., max_length=100)
    score: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestions(BaseModel):
    domain: Optional[str]=None
    experience_level: Optional[str]=None
    question_text: str = Field(..., max_length=100)
    answer_text: Optional[str]=None
    key_points: Optional[str]=None
    difficulty: Optional[str]=None
    question_type: Optional[str]=None
    company_tag: Optional[str]=None
    is_ai_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    domain: Optional[str]=None
    experience_level: Optional[str]=None
    question_text: str = Field(..., max_length=100)
    answer_text: Optional[str]=None
    key_points: Optional[str]=None
    difficulty: Optional[str]=None
    question_type: Optional[str]=None
    company_tag: Optional[str]=None
    is_ai_generated: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanyQuestions(BaseModel):
    company_prep_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanyQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    company_prep_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCodingChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: Optional[str]=None
    description: Optional[str]=None
    domain: Optional[str]=None
    difficulty: Optional[str]=None
    starter_code: Optional[str]=None
    test_cases: Optional[str]=None
    expected_output: Optional[str]=None
    experience_level: Optional[str]=None
    hints: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostResumes(BaseModel):
    user_id: Union[int, float] = Field(...)
    file_url: Optional[str]=None
    parsed_text: Optional[str]=None
    ats_score: Optional[Union[int, float]]=None
    keyword_gaps: Optional[str]=None
    ai_suggestions: Optional[str]=None
    target_job_description: Optional[str]=None
    analyzed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutResumesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    file_url: Optional[str]=None
    parsed_text: Optional[str]=None
    ats_score: Optional[Union[int, float]]=None
    keyword_gaps: Optional[str]=None
    ai_suggestions: Optional[str]=None
    target_job_description: Optional[str]=None
    analyzed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    experience_level: Optional[str]=None
    selected_domains: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockInterviewSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    session_mode: Optional[str]=None
    domain_focus: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    overall_score: Optional[Union[int, float]]=None
    accuracy_score: Optional[Union[int, float]]=None
    communication_score: Optional[Union[int, float]]=None
    completeness_score: Optional[Union[int, float]]=None
    transcript: Optional[str]=None
    ai_feedback: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockInterviewSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_mode: Optional[str]=None
    domain_focus: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    overall_score: Optional[Union[int, float]]=None
    accuracy_score: Optional[Union[int, float]]=None
    communication_score: Optional[Union[int, float]]=None
    completeness_score: Optional[Union[int, float]]=None
    transcript: Optional[str]=None
    ai_feedback: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCodingChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_coding_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanyQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_company_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanyPrepIdQueryParams(BaseModel):
    """Query parameter validation for get_company_prep_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanyQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_company_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanyPrepIdQueryParams(BaseModel):
    """Query parameter validation for delete_company_prep_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCodingChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_coding_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetResumesIdQueryParams(BaseModel):
    """Query parameter validation for get_resumes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteResumesIdQueryParams(BaseModel):
    """Query parameter validation for delete_resumes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
