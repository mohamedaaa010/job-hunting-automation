-- Job Hunting Automation System - Supabase Schema
-- Created: 2026-03-26
-- Tables for jobs, scoring, applications, documents, and audit trail

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- === CANDIDATE PROFILE ===
CREATE TABLE candidates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email VARCHAR(255) UNIQUE NOT NULL,
  phone VARCHAR(20),
  location VARCHAR(255),
  work_authorization VARCHAR(255),
  target_roles TEXT[] DEFAULT ARRAY[]::TEXT[],
  seniority VARCHAR(50),
  languages JSONB DEFAULT '{}'::JSONB,
  skills TEXT[] DEFAULT ARRAY[]::TEXT[],
  salary_expectation INT,
  salary_min INT,
  salary_max INT,
  notice_period_days INT,
  resume_master TEXT,
  cover_letter_style JSONB DEFAULT '{}'::JSONB,
  preferences JSONB DEFAULT '{}'::JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- === JOBS ===
CREATE TABLE jobs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  source VARCHAR(50) NOT NULL, -- 'englishjobs', 'stepstone', 'linkedin'
  source_id VARCHAR(255),
  title VARCHAR(255) NOT NULL,
  company VARCHAR(255) NOT NULL,
  location VARCHAR(255),
  remote_type VARCHAR(50), -- 'remote', 'hybrid', 'onsite'
  salary_min INT,
  salary_max INT,
  salary_currency VARCHAR(10) DEFAULT 'EUR',
  job_description TEXT,
  requirements TEXT,
  preferred_qualifications TEXT,
  employment_type VARCHAR(50), -- 'full-time', 'contract', 'freelance'
  seniority VARCHAR(50),
  application_url VARCHAR(2048) UNIQUE NOT NULL,
  source_url VARCHAR(2048),
  date_posted TIMESTAMP WITH TIME ZONE,
  language_requirement VARCHAR(100),
  keywords TEXT[] DEFAULT ARRAY[]::TEXT[],
  sponsorship_available BOOLEAN DEFAULT FALSE,
  easy_apply BOOLEAN DEFAULT FALSE,
  raw_payload JSONB DEFAULT '{}'::JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT unique_job_per_source UNIQUE(source, source_id)
);

-- === JOB SCORES ===
CREATE TABLE job_scores (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
  total_score FLOAT CHECK (total_score >= 0 AND total_score <= 100),
  skills_match FLOAT,
  seniority_match FLOAT,
  language_match FLOAT,
  location_match FLOAT,
  salary_match FLOAT,
  role_alignment FLOAT,
  explanation TEXT,
  red_flags TEXT[] DEFAULT ARRAY[]::TEXT[],
  should_apply BOOLEAN DEFAULT FALSE,
  confidence FLOAT,
  scoring_method VARCHAR(50), -- 'deterministic', 'semantic', 'hybrid'
  scored_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT unique_score_per_job UNIQUE(job_id, candidate_id)
);

-- === APPLICATIONS ===
CREATE TABLE applications (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
  status VARCHAR(50) DEFAULT 'discovered', -- 'discovered', 'scored', 'shortlisted', 'awaiting_approval', 'applying', 'applied', 'failed', 'requires_manual_action', 'interview', 'rejected'
  approval_status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'approved', 'rejected'
  approval_reason TEXT,
  ats_type VARCHAR(50), -- 'workday', 'greenhouse', 'lever', 'custom', 'unknown'
  application_url VARCHAR(2048),
  application_method VARCHAR(50), -- 'easy_apply', 'external', 'browser_automation'
  applied_at TIMESTAMP WITH TIME ZONE,
  failure_reason TEXT,
  screenshot_path VARCHAR(2048), -- relative path to screenshot
  browser_session_saved BOOLEAN DEFAULT FALSE,
  notes TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT unique_application UNIQUE(job_id, candidate_id)
);

-- === GENERATED DOCUMENTS ===
CREATE TABLE generated_documents (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
  document_type VARCHAR(50) NOT NULL, -- 'cover_letter', 'resume', 'outreach'
  content TEXT NOT NULL,
  file_path VARCHAR(2048),
  generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  used_in_application BOOLEAN DEFAULT FALSE,
  generation_model VARCHAR(50), -- 'claude-opus', 'claude-haiku'
  generation_cost FLOAT -- in USD for tracking
);

-- === APPROVALS ===
CREATE TABLE approvals (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  approval_type VARCHAR(50) NOT NULL, -- 'before_apply', 'before_outreach', 'high_risk'
  reason TEXT,
  telegram_message_id BIGINT,
  user_response VARCHAR(50), -- 'approved', 'rejected', 'pending'
  user_response_at TIMESTAMP WITH TIME ZONE,
  context JSONB DEFAULT '{}'::JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT unique_approval_per_job UNIQUE(job_id, approval_type)
);

-- === TELEGRAM NOTIFICATIONS ===
CREATE TABLE telegram_notifications (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  chat_id BIGINT NOT NULL,
  message_type VARCHAR(50) NOT NULL, -- 'alert', 'approval_request', 'digest', 'failure', 'success'
  job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
  message_text TEXT NOT NULL,
  telegram_message_id BIGINT,
  sent_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  read_at TIMESTAMP WITH TIME ZONE,
  user_action VARCHAR(50) -- 'approve', 'reject', 'ignore'
);

-- === AUDIT LOGS ===
CREATE TABLE logs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  level VARCHAR(20) NOT NULL, -- 'DEBUG', 'INFO', 'WARNING', 'ERROR'
  component VARCHAR(50) NOT NULL, -- 'ingestion', 'scoring', 'application', 'telegram', 'database'
  message TEXT NOT NULL,
  context JSONB DEFAULT '{}'::JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- === INDEXES FOR PERFORMANCE ===
CREATE INDEX idx_jobs_source ON jobs(source);
CREATE INDEX idx_jobs_company ON jobs(company);
CREATE INDEX idx_jobs_created_at ON jobs(created_at DESC);
CREATE INDEX idx_job_scores_candidate_id ON job_scores(candidate_id);
CREATE INDEX idx_job_scores_total_score ON job_scores(total_score DESC);
CREATE INDEX idx_applications_candidate_id ON applications(candidate_id);
CREATE INDEX idx_applications_status ON applications(status);
CREATE INDEX idx_applications_created_at ON applications(created_at DESC);
CREATE INDEX idx_approvals_job_id ON approvals(job_id);
CREATE INDEX idx_approvals_status ON approvals(user_response);
CREATE INDEX idx_telegram_notifications_chat_id ON telegram_notifications(chat_id);
CREATE INDEX idx_logs_component ON logs(component);
CREATE INDEX idx_logs_created_at ON logs(created_at DESC);

-- === UPDATED_AT TRIGGERS ===
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_candidates_updated_at
BEFORE UPDATE ON candidates
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_jobs_updated_at
BEFORE UPDATE ON jobs
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_applications_updated_at
BEFORE UPDATE ON applications
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

-- === VIEWS FOR COMMON QUERIES ===

-- High-fit jobs awaiting approval
CREATE VIEW high_fit_jobs_pending AS
SELECT 
  j.id,
  j.title,
  j.company,
  j.salary_min,
  j.salary_max,
  js.total_score,
  a.approval_status,
  a.created_at
FROM jobs j
JOIN job_scores js ON j.id = js.job_id
JOIN applications a ON j.id = a.job_id
WHERE js.total_score >= 70
  AND a.approval_status = 'pending'
ORDER BY js.total_score DESC;

-- Recently applied jobs
CREATE VIEW recently_applied AS
SELECT 
  j.title,
  j.company,
  a.applied_at,
  a.status
FROM jobs j
JOIN applications a ON j.id = a.job_id
WHERE a.applied_at IS NOT NULL
ORDER BY a.applied_at DESC
LIMIT 20;

-- Job sources summary
CREATE VIEW job_sources_summary AS
SELECT 
  source,
  COUNT(*) as total_jobs,
  COUNT(CASE WHEN created_at > NOW() - INTERVAL '7 days' THEN 1 END) as jobs_this_week
FROM jobs
GROUP BY source
ORDER BY total_jobs DESC;

-- === ROW-LEVEL SECURITY (optional, for future multi-user) ===
-- Uncomment if you want RLS enabled
-- ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE job_scores ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE applications ENABLE ROW LEVEL SECURITY;

-- === SAMPLE INSERT (candidates) ===
-- INSERT INTO candidates (email, phone, location, target_roles, seniority, salary_expectation)
-- VALUES (
--   'mohamed_merei@outlook.com',
--   '+49 1520 6162794',
--   'Cottbus, Germany',
--   ARRAY['Investment Analyst', 'Financial Analyst', 'L&D Manager'],
--   'mid-level',
--   51000
-- );

COMMIT;
