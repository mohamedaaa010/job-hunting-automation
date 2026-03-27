"""
Data models for Job Hunting Automation System.
Uses Pydantic v2 for type safety and validation.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, HttpUrl, validator


# === ENUMS ===

class RemoteType(str, Enum):
    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"


class EmploymentType(str, Enum):
    FULL_TIME = "full-time"
    CONTRACT = "contract"
    FREELANCE = "freelance"
    TEMP = "temporary"


class ScoringMethod(str, Enum):
    DETERMINISTIC = "deterministic"
    SEMANTIC = "semantic"
    HYBRID = "hybrid"


class ApplicationStatus(str, Enum):
    DISCOVERED = "discovered"
    PARSED = "parsed"
    SCORED = "scored"
    SHORTLISTED = "shortlisted"
    AWAITING_APPROVAL = "awaiting_approval"
    APPLYING = "applying"
    APPLIED = "applied"
    FAILED = "failed"
    REQUIRES_MANUAL_ACTION = "requires_manual_action"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class DocumentType(str, Enum):
    COVER_LETTER = "cover_letter"
    RESUME = "resume"
    OUTREACH = "outreach"


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


# === JOB MODELS ===

class Job(BaseModel):
    """Complete job listing"""
    
    id: Optional[str] = None  # UUID from DB
    source: str  # 'englishjobs', 'stepstone', 'linkedin'
    source_id: str  # External job ID
    title: str
    company: str
    location: Optional[str] = None
    remote_type: Optional[RemoteType] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: str = "EUR"
    job_description: str
    requirements: Optional[str] = None
    preferred_qualifications: Optional[str] = None
    employment_type: Optional[EmploymentType] = None
    seniority: Optional[str] = None
    application_url: str
    source_url: Optional[str] = None
    date_posted: Optional[datetime] = None
    language_requirement: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    sponsorship_available: bool = False
    easy_apply: bool = False
    raw_payload: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True
    
    @validator('salary_min', 'salary_max')
    def salary_positive(cls, v):
        if v is not None and v < 0:
            raise ValueError('Salary must be positive')
        return v


class JobScore(BaseModel):
    """Scoring result for a job"""
    
    id: Optional[str] = None
    job_id: str
    candidate_id: str
    total_score: float = Field(..., ge=0, le=100)
    skills_match: float = Field(default=0, ge=0, le=100)
    seniority_match: float = Field(default=0, ge=0, le=100)
    language_match: float = Field(default=0, ge=0, le=100)
    location_match: float = Field(default=0, ge=0, le=100)
    salary_match: float = Field(default=0, ge=0, le=100)
    role_alignment: float = Field(default=0, ge=0, le=100)
    explanation: str  # Why this score
    red_flags: List[str] = Field(default_factory=list)
    should_apply: bool
    confidence: float = Field(default=0.5, ge=0, le=1)
    scoring_method: ScoringMethod
    scored_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


# === CANDIDATE MODELS ===

class CandidateLanguage(BaseModel):
    """Language proficiency"""
    level: str  # 'A1', 'A2', 'B1', 'B2', 'C1', 'C2'
    reading: Optional[str] = None
    writing: Optional[str] = None
    speaking: Optional[str] = None
    listening: Optional[str] = None
    certification: Optional[str] = None


class CandidateProfile(BaseModel):
    """User's candidate profile for scoring"""
    
    id: Optional[str] = None
    email: str
    phone: Optional[str] = None
    location: str
    work_authorization: str
    target_roles: List[str]
    seniority: str
    languages: Dict[str, CandidateLanguage]
    skills: List[str]
    salary_expectation: int
    salary_min: int
    salary_max: int
    notice_period_days: int = 30
    resume_master: Optional[str] = None
    cover_letter_style: Dict[str, Any] = Field(default_factory=dict)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# === APPLICATION MODELS ===

class Application(BaseModel):
    """Job application tracking"""
    
    id: Optional[str] = None
    job_id: str
    candidate_id: str
    status: ApplicationStatus = ApplicationStatus.DISCOVERED
    approval_status: ApprovalStatus = ApprovalStatus.PENDING
    approval_reason: Optional[str] = None
    ats_type: Optional[str] = None  # 'workday', 'greenhouse', 'lever', etc.
    application_url: str
    application_method: Optional[str] = None  # 'easy_apply', 'external', 'browser_automation'
    applied_at: Optional[datetime] = None
    failure_reason: Optional[str] = None
    screenshot_path: Optional[str] = None
    browser_session_saved: bool = False
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


class Approval(BaseModel):
    """Human approval record"""
    
    id: Optional[str] = None
    job_id: str
    approval_type: str  # 'before_apply', 'before_outreach', 'high_risk'
    reason: str
    telegram_message_id: Optional[int] = None
    user_response: ApprovalStatus = ApprovalStatus.PENDING
    user_response_at: Optional[datetime] = None
    context: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


# === DOCUMENT MODELS ===

class GeneratedDocument(BaseModel):
    """Generated cover letter, resume, or outreach"""
    
    id: Optional[str] = None
    job_id: str
    candidate_id: str
    document_type: DocumentType
    content: str
    file_path: Optional[str] = None
    generated_at: Optional[datetime] = None
    used_in_application: bool = False
    generation_model: Optional[str] = None
    generation_cost: Optional[float] = None
    
    class Config:
        use_enum_values = True


# === NOTIFICATION MODELS ===

class TelegramNotification(BaseModel):
    """Telegram message record"""
    
    id: Optional[str] = None
    chat_id: int
    message_type: str  # 'alert', 'approval_request', 'digest', 'failure', 'success'
    job_id: Optional[str] = None
    message_text: str
    telegram_message_id: Optional[int] = None
    sent_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
    user_action: Optional[str] = None  # 'approve', 'reject', 'ignore'


class ApprovalRequest(BaseModel):
    """Telegram approval request format"""
    
    job_id: str
    job_title: str
    company: str
    score: float
    salary: Optional[str] = None
    top_reason: str
    red_flag: Optional[str] = None
    action_text: str = "Reply: /approve {job_id} or /reject {job_id}"


# === LOGGING MODELS ===

class LogEntry(BaseModel):
    """Audit log entry"""
    
    id: Optional[str] = None
    level: LogLevel
    component: str  # 'ingestion', 'scoring', 'application', 'telegram', 'database'
    message: str
    context: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


# === CONFIGURATION MODELS ===

class ScoringConfig(BaseModel):
    """Scoring rules configuration"""
    
    # Weights (must sum to 1.0)
    skills_weight: float = 0.35
    seniority_weight: float = 0.20
    location_weight: float = 0.15
    salary_weight: float = 0.15
    role_alignment_weight: float = 0.10
    language_weight: float = 0.05
    
    # Thresholds
    should_apply_threshold: float = 0.65  # Apply if score > 65
    approval_threshold: float = 0.70  # Request approval if score 70-85
    auto_shortlist_threshold: float = 0.85  # Shortlist if score > 85
    
    @validator('skills_weight', 'seniority_weight', 'location_weight', 'salary_weight', 'role_alignment_weight', 'language_weight')
    def validate_weights(cls, v):
        if v < 0 or v > 1:
            raise ValueError('Weight must be between 0 and 1')
        return v


class JobSourceConfig(BaseModel):
    """Single job source configuration"""
    
    enabled: bool = True
    priority: int = 1
    name: str
    base_url: str
    scrape_type: str  # 'dynamic', 'static', 'api'
    rate_limit_requests_per_minute: int = 10
    dedup_field: str = "application_url"


# === RESPONSE MODELS ===

class ScoringResult(BaseModel):
    """Result of scoring a job"""
    
    job: Job
    score: JobScore
    should_apply: bool
    approval_needed: bool
    reason: str


class IngestionResult(BaseModel):
    """Result of ingesting from one source"""
    
    source: str
    jobs_found: int
    jobs_new: int
    jobs_duplicates: int
    errors: List[str] = Field(default_factory=list)
    duration_seconds: float


class ApplicationResult(BaseModel):
    """Result of an application attempt"""
    
    job_id: str
    success: bool
    status: ApplicationStatus
    message: str
    screenshot_path: Optional[str] = None
    requires_manual_action: bool = False
    reason: Optional[str] = None


# === BATCH OPERATIONS ===

class BatchScoringRequest(BaseModel):
    """Score multiple jobs"""
    
    job_ids: List[str]
    candidate_id: str
    scoring_method: ScoringMethod = ScoringMethod.HYBRID


class BatchScoringResult(BaseModel):
    """Result of batch scoring"""
    
    completed: int
    failed: int
    errors: List[str] = Field(default_factory=list)
    scores: List[JobScore] = Field(default_factory=list)


# === UTILITY ===

class HealthCheck(BaseModel):
    """System health status"""
    
    status: str  # 'healthy', 'degraded', 'unhealthy'
    timestamp: datetime
    components: Dict[str, str] = Field(default_factory=dict)  # 'database': 'ok', 'telegram': 'error'
    message: Optional[str] = None


---
# EOF models.py
