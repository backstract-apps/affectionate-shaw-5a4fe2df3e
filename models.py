from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CodingChallenges(Base):
    __tablename__ = "coding_challenges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=True)
    description = Column(String, nullable=True)
    domain = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    starter_code = Column(String, nullable=True)
    test_cases = Column(String, nullable=True)
    expected_output = Column(String, nullable=True)
    experience_level = Column(String, nullable=True)
    hints = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CompanyPrep(Base):
    __tablename__ = "company_prep"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String)
    industry = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CompanyQuestions(Base):
    __tablename__ = "company_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_prep_id = Column(Integer)
    question_id = Column(Integer)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyQuizzes(Base):
    __tablename__ = "daily_quizzes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    quiz_date_dt = Column(DateTime, server_default=text_sql("now()"))
    score = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MockInterviewSessions(Base):
    __tablename__ = "mock_interview_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_mode = Column(String, nullable=True)
    domain_focus = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    overall_score = Column(Integer, nullable=True)
    accuracy_score = Column(Integer, nullable=True)
    communication_score = Column(Integer, nullable=True)
    completeness_score = Column(Integer, nullable=True)
    transcript = Column(String, nullable=True)
    ai_feedback = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Questions(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    domain = Column(String, nullable=True)
    experience_level = Column(String, nullable=True)
    question_text = Column(String)
    answer_text = Column(String, nullable=True)
    key_points = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    question_type = Column(String, nullable=True)
    company_tag = Column(String, nullable=True)
    is_ai_generated = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Resumes(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    file_url = Column(String, nullable=True)
    parsed_text = Column(String, nullable=True)
    ats_score = Column(Integer, nullable=True)
    keyword_gaps = Column(String, nullable=True)
    ai_suggestions = Column(String, nullable=True)
    target_job_description = Column(String, nullable=True)
    analyzed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subscriptions(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    tier = Column(String)
    start_date_dt = Column(DateTime, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    entity_type = Column(String)
    entity_id = Column(Integer)
    status = Column(String)
    score = Column(Integer, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    theme = Column(String, nullable=True)
    notifications_enabled = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    experience_level = Column(String, nullable=True)
    selected_domains = Column(String, nullable=True)
    subscription_tier = Column(String, nullable=True)
    streak_count = Column(Integer, nullable=True)
    last_active_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


