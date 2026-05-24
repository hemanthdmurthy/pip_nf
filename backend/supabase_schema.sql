-- =========================================================================
-- PLACEMENT INTEL PORTAL - DSA BUDDY ECOSYSTEM
-- SUPABASE CENTRAL INTELLIGENCE DATABASE SCHEMA & MIGRATION
-- =========================================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- -------------------------------------------------------------------------
-- TABLE 1: company_dsa_analysis
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS company_dsa_analysis (
    company_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name TEXT UNIQUE NOT NULL,
    predicted_dsa_level TEXT NOT NULL, -- "Easy", "Medium", "Hard"
    oa_difficulty TEXT NOT NULL,       -- "Medium-Hard", "Very Hard", etc.
    coding_intensity TEXT NOT NULL,    -- "High", "Extreme", etc.
    confidence_score NUMERIC DEFAULT 0.0 CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    interview_style TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- -------------------------------------------------------------------------
-- TABLE 2: dsa_topic_weights
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dsa_topic_weights (
    topic_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID REFERENCES company_dsa_analysis(company_id) ON DELETE CASCADE,
    topic_name TEXT NOT NULL,
    weightage NUMERIC NOT NULL CHECK (weightage >= 0.0 AND weightage <= 1.0),
    difficulty_level TEXT NOT NULL,
    reasoning TEXT,
    UNIQUE(company_id, topic_name)
);

-- -------------------------------------------------------------------------
-- TABLE 3: dsa_questions
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dsa_questions (
    question_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_platform TEXT NOT NULL, -- "LeetCode", "Codeforces", "HackerRank"
    title TEXT NOT NULL UNIQUE,
    difficulty TEXT NOT NULL,      -- "Easy", "Medium", "Hard"
    tags TEXT[] DEFAULT '{}',
    acceptance_rate NUMERIC,
    url TEXT,
    frequency_score NUMERIC DEFAULT 0.0,
    topic_mapping TEXT NOT NULL,   -- Primary topic (e.g. "Dynamic Programming")
    company_relevance JSONB DEFAULT '{}', -- e.g. {"Google": 0.95, "Meta": 0.88}
    cached_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- -------------------------------------------------------------------------
-- TABLE 4: student_submissions
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS student_submissions (
    submission_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL, -- References auth.users in Supabase
    question_id UUID REFERENCES dsa_questions(question_id) ON DELETE CASCADE,
    language TEXT NOT NULL,
    source_code TEXT NOT NULL,
    execution_status TEXT NOT NULL, -- "Accepted", "Wrong Answer", "Runtime Error", "Compilation Error"
    runtime NUMERIC DEFAULT 0.0,    -- in seconds
    memory_used TEXT DEFAULT '0MB', -- e.g. "12.4MB"
    passed_testcases INTEGER DEFAULT 0,
    failed_testcases INTEGER DEFAULT 0,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- -------------------------------------------------------------------------
-- TABLE 5: ai_code_analysis
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai_code_analysis (
    analysis_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    submission_id UUID REFERENCES student_submissions(submission_id) ON DELETE CASCADE,
    student_id UUID NOT NULL, -- Included for direct RLS enforcement and analytics
    correctness_score NUMERIC DEFAULT 0.0 CHECK (correctness_score >= 0.0 AND correctness_score <= 100.0),
    optimization_score NUMERIC DEFAULT 0.0 CHECK (optimization_score >= 0.0 AND optimization_score <= 100.0),
    code_quality_score NUMERIC DEFAULT 0.0 CHECK (code_quality_score >= 0.0 AND code_quality_score <= 100.0),
    edge_case_score NUMERIC DEFAULT 0.0 CHECK (edge_case_score >= 0.0 AND edge_case_score <= 100.0),
    interview_readiness_score NUMERIC DEFAULT 0.0 CHECK (interview_readiness_score >= 0.0 AND interview_readiness_score <= 100.0),
    strengths TEXT[] DEFAULT '{}',
    weaknesses TEXT[] DEFAULT '{}',
    improvements TEXT[] DEFAULT '{}',
    detected_topics TEXT[] DEFAULT '{}',
    ai_feedback TEXT NOT NULL,
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- -------------------------------------------------------------------------
-- TABLE 6: readiness_scores
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS readiness_scores (
    readiness_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID UNIQUE NOT NULL,
    overall_readiness NUMERIC DEFAULT 0.0 CHECK (overall_readiness >= 0.0 AND overall_readiness <= 100.0),
    company_specific_readiness JSONB DEFAULT '{}', -- e.g., {"Google": 78.5, "Meta": 82.0}
    consistency_score NUMERIC DEFAULT 0.0 CHECK (consistency_score >= 0.0 AND consistency_score <= 100.0),
    optimization_skill NUMERIC DEFAULT 0.0 CHECK (optimization_skill >= 0.0 AND optimization_skill <= 100.0),
    hard_problem_skill NUMERIC DEFAULT 0.0 CHECK (hard_problem_skill >= 0.0 AND hard_problem_skill <= 100.0),
    coding_speed NUMERIC DEFAULT 0.0 CHECK (coding_speed >= 0.0 AND coding_speed <= 100.0),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- -------------------------------------------------------------------------
-- TABLE 7: topic_readiness
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS topic_readiness (
    topic_readiness_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL,
    topic_name TEXT NOT NULL,
    readiness_percentage NUMERIC DEFAULT 0.0 CHECK (readiness_percentage >= 0.0 AND readiness_percentage <= 100.0),
    solved_count INTEGER DEFAULT 0,
    weak_area_score NUMERIC DEFAULT 0.0,
    confidence_level TEXT NOT NULL, -- "Low", "Medium", "High"
    UNIQUE(student_id, topic_name)
);

-- -------------------------------------------------------------------------
-- TABLE 8: weakness_tracking
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS weakness_tracking (
    weakness_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL,
    weak_topic TEXT NOT NULL,
    weakness_reason TEXT NOT NULL,
    severity TEXT NOT NULL, -- "Critical", "Moderate", "Minor"
    detected_frequency INTEGER DEFAULT 1,
    last_detected TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    UNIQUE(student_id, weak_topic)
);

-- -------------------------------------------------------------------------
-- TABLE 9: coding_sessions
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS coding_sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL,
    start_time TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE,
    solved_questions INTEGER DEFAULT 0,
    average_accuracy NUMERIC DEFAULT 0.0 CHECK (average_accuracy >= 0.0 AND average_accuracy <= 100.0),
    average_speed NUMERIC DEFAULT 0.0, -- seconds per problem
    session_score NUMERIC DEFAULT 0.0
);

-- -------------------------------------------------------------------------
-- TABLE 10: oa_simulation_results
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS oa_simulation_results (
    oa_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL,
    company_target TEXT NOT NULL,
    total_questions INTEGER NOT NULL,
    solved_questions INTEGER DEFAULT 0,
    accuracy NUMERIC DEFAULT 0.0 CHECK (accuracy >= 0.0 AND accuracy <= 100.0),
    completion_time NUMERIC DEFAULT 0.0, -- in seconds
    readiness_impact NUMERIC DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- -------------------------------------------------------------------------
-- TABLE 11: recommendation_history
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recommendation_history (
    recommendation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL,
    recommended_question_id UUID REFERENCES dsa_questions(question_id) ON DELETE CASCADE,
    recommendation_reason TEXT NOT NULL,
    recommendation_type TEXT NOT NULL, -- "Weakness Remediation", "Company Focus", "Consistency Booster"
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- =========================================================================
-- INDEX OPTIMIZATIONS (FOR SPEED AND EFICIENT JOINS)
-- =========================================================================

CREATE INDEX IF NOT EXISTS idx_student_submissions_student_id ON student_submissions(student_id);
CREATE INDEX IF NOT EXISTS idx_student_submissions_question_id ON student_submissions(question_id);
CREATE INDEX IF NOT EXISTS idx_ai_code_analysis_submission_id ON ai_code_analysis(submission_id);
CREATE INDEX IF NOT EXISTS idx_ai_code_analysis_student_id ON ai_code_analysis(student_id);
CREATE INDEX IF NOT EXISTS idx_readiness_scores_student_id ON readiness_scores(student_id);
CREATE INDEX IF NOT EXISTS idx_topic_readiness_student_id ON topic_readiness(student_id);
CREATE INDEX IF NOT EXISTS idx_topic_readiness_topic_name ON topic_readiness(topic_name);
CREATE INDEX IF NOT EXISTS idx_weakness_tracking_student_id ON weakness_tracking(student_id);
CREATE INDEX IF NOT EXISTS idx_weakness_tracking_weak_topic ON weakness_tracking(weak_topic);
CREATE INDEX IF NOT EXISTS idx_coding_sessions_student_id ON coding_sessions(student_id);
CREATE INDEX IF NOT EXISTS idx_oa_simulation_results_student_id ON oa_simulation_results(student_id);
CREATE INDEX IF NOT EXISTS idx_recommendation_history_student_id ON recommendation_history(student_id);
CREATE INDEX IF NOT EXISTS idx_dsa_topic_weights_company_id ON dsa_topic_weights(company_id);

-- =========================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- =========================================================================

-- Enable RLS on all student/user-facing tables
ALTER TABLE student_submissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_code_analysis ENABLE ROW LEVEL SECURITY;
ALTER TABLE readiness_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE topic_readiness ENABLE ROW LEVEL SECURITY;
ALTER TABLE weakness_tracking ENABLE ROW LEVEL SECURITY;
ALTER TABLE coding_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE oa_simulation_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendation_history ENABLE ROW LEVEL SECURITY;

-- 1. Policies for student_submissions
CREATE POLICY "Allow students to manage their own submissions" ON student_submissions
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 2. Policies for ai_code_analysis
CREATE POLICY "Allow students to view their own AI code analyses" ON ai_code_analysis
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 3. Policies for readiness_scores
CREATE POLICY "Allow students to access their own readiness scores" ON readiness_scores
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 4. Policies for topic_readiness
CREATE POLICY "Allow students to access their own topic readiness records" ON topic_readiness
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 5. Policies for weakness_tracking
CREATE POLICY "Allow students to manage their own weakness tracking records" ON weakness_tracking
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 6. Policies for coding_sessions
CREATE POLICY "Allow students to manage their own coding sessions" ON coding_sessions
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 7. Policies for oa_simulation_results
CREATE POLICY "Allow students to manage their own OA simulation results" ON oa_simulation_results
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 8. Policies for recommendation_history
CREATE POLICY "Allow students to access their own recommendation history" ON recommendation_history
    FOR ALL USING (auth.uid() = student_id) WITH CHECK (auth.uid() = student_id);

-- 9. Read-only policy for public-facing tables (if needed by anonymous/authenticated users)
ALTER TABLE company_dsa_analysis ENABLE ROW LEVEL SECURITY;
ALTER TABLE dsa_topic_weights ENABLE ROW LEVEL SECURITY;
ALTER TABLE dsa_questions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow read-only access to company analyses" ON company_dsa_analysis
    FOR SELECT USING (true);

CREATE POLICY "Allow read-only access to topic weights" ON dsa_topic_weights
    FOR SELECT USING (true);

CREATE POLICY "Allow read-only access to questions catalog" ON dsa_questions
    FOR SELECT USING (true);
