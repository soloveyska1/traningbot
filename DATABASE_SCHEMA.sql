-- AI Fitness Coach Database Schema
-- PostgreSQL 15+ with TimescaleDB extension

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "timescaledb";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy search

-- ============================================================================
-- USERS & AUTHENTICATION
-- ============================================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    sex VARCHAR(20) CHECK (sex IN ('male', 'female', 'other')),
    timezone VARCHAR(50) DEFAULT 'UTC',

    -- Subscription
    subscription_tier VARCHAR(50) DEFAULT 'free',
    subscription_expires_at TIMESTAMP WITH TIME ZONE,

    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_email_verified BOOLEAN DEFAULT FALSE,

    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE,

    -- Indexes
    CONSTRAINT valid_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);

-- ============================================================================
-- BIOMETRIC & MEDICAL PROFILES
-- ============================================================================

CREATE TABLE biometric_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Measurements
    height_cm DECIMAL(5,2) NOT NULL CHECK (height_cm > 0),
    weight_kg DECIMAL(5,2) NOT NULL CHECK (weight_kg > 0),
    body_fat_percentage DECIMAL(4,2) CHECK (body_fat_percentage >= 0 AND body_fat_percentage <= 100),

    -- Vital signs
    resting_heart_rate INTEGER CHECK (resting_heart_rate > 0 AND resting_heart_rate < 200),
    blood_pressure_systolic INTEGER CHECK (blood_pressure_systolic > 0),
    blood_pressure_diastolic INTEGER CHECK (blood_pressure_diastolic > 0),

    -- Calculated fields
    bmi DECIMAL(4,2) GENERATED ALWAYS AS (weight_kg / ((height_cm / 100) * (height_cm / 100))) STORED,
    lean_body_mass_kg DECIMAL(5,2) GENERATED ALWAYS AS (
        CASE
            WHEN body_fat_percentage IS NOT NULL
            THEN weight_kg * (1 - body_fat_percentage / 100)
            ELSE NULL
        END
    ) STORED,

    measured_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_biometric_profiles_user_id ON biometric_profiles(user_id);
CREATE INDEX idx_biometric_profiles_measured_at ON biometric_profiles(measured_at DESC);

CREATE TABLE medical_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Cardiovascular
    has_heart_condition BOOLEAN DEFAULT FALSE,
    heart_condition_details TEXT,
    has_high_blood_pressure BOOLEAN DEFAULT FALSE,

    -- Musculoskeletal
    has_joint_issues BOOLEAN DEFAULT FALSE,
    joint_issues JSONB DEFAULT '[]',  -- ["knee", "shoulder", "lower_back"]
    previous_injuries JSONB DEFAULT '[]',
    -- [{"type": "ACL tear", "location": "right_knee", "date": "2022-03", "fully_recovered": true}]

    -- Metabolic
    has_diabetes BOOLEAN DEFAULT FALSE,
    diabetes_type VARCHAR(50),
    has_thyroid_condition BOOLEAN DEFAULT FALSE,
    thyroid_details TEXT,

    -- Medications
    current_medications JSONB DEFAULT '[]',
    -- [{"name": "Lisinopril", "purpose": "blood_pressure", "notes": "may affect heart rate"}]

    -- Pregnancy/postpartum
    is_pregnant BOOLEAN DEFAULT FALSE,
    weeks_pregnant INTEGER CHECK (weeks_pregnant >= 0 AND weeks_pregnant <= 42),
    is_postpartum BOOLEAN DEFAULT FALSE,
    weeks_postpartum INTEGER CHECK (weeks_postpartum >= 0),

    -- Other
    has_asthma BOOLEAN DEFAULT FALSE,
    allergies TEXT[],

    -- Clearance
    cleared_by_physician BOOLEAN DEFAULT FALSE,
    physician_notes TEXT,
    physician_clearance_date DATE,

    -- Generated contraindications
    contraindicated_exercises TEXT[],
    exercise_modifications JSONB DEFAULT '{}',

    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_medical_profiles_user_id ON medical_profiles(user_id);

CREATE TABLE fitness_assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Strength (estimated 1RM in kg)
    squat_1rm_kg DECIMAL(6,2),
    bench_press_1rm_kg DECIMAL(6,2),
    deadlift_1rm_kg DECIMAL(6,2),
    overhead_press_1rm_kg DECIMAL(6,2),

    -- Endurance
    vo2_max_estimated DECIMAL(5,2),  -- ml/kg/min
    resting_hr INTEGER,
    max_hr_observed INTEGER,

    -- Flexibility (cm or score 1-10)
    sit_and_reach_cm DECIMAL(5,2),
    shoulder_mobility_score INTEGER CHECK (shoulder_mobility_score >= 1 AND shoulder_mobility_score <= 10),
    hip_mobility_score INTEGER CHECK (hip_mobility_score >= 1 AND hip_mobility_score <= 10),

    -- Movement quality (scores 1-10)
    bodyweight_squat_score INTEGER CHECK (bodyweight_squat_score >= 1 AND bodyweight_squat_score <= 10),
    push_up_form_score INTEGER CHECK (push_up_form_score >= 1 AND push_up_form_score <= 10),
    plank_duration_seconds INTEGER,

    -- Experience
    years_training_experience DECIMAL(4,1) NOT NULL,
    experience_level VARCHAR(50) CHECK (experience_level IN
        ('beginner', 'novice', 'intermediate', 'advanced', 'elite')),

    assessed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_fitness_assessments_user_id ON fitness_assessments(user_id);
CREATE INDEX idx_fitness_assessments_assessed_at ON fitness_assessments(assessed_at DESC);

-- ============================================================================
-- GOALS & PREFERENCES
-- ============================================================================

CREATE TABLE user_goals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Goal definition
    primary_goal VARCHAR(100) CHECK (primary_goal IN (
        'strength', 'hypertrophy', 'fat_loss', 'endurance',
        'athletic_performance', 'general_fitness', 'rehabilitation'
    )),
    goal_deadline DATE,

    -- Specific targets
    target_weight_kg DECIMAL(5,2),
    target_body_fat_percentage DECIMAL(4,2),
    target_squat_1rm_kg DECIMAL(6,2),
    target_bench_1rm_kg DECIMAL(6,2),
    target_deadlift_1rm_kg DECIMAL(6,2),

    -- Qualitative goals
    qualitative_goals TEXT[],

    -- Constraints
    available_days_per_week INTEGER CHECK (available_days_per_week >= 1 AND available_days_per_week <= 7),
    session_duration_minutes INTEGER CHECK (session_duration_minutes > 0),
    preferred_training_times TEXT[],  -- ['morning', 'lunchtime', 'evening']

    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_user_goals_user_id ON user_goals(user_id);
CREATE INDEX idx_user_goals_active ON user_goals(user_id, is_active);

CREATE TABLE user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Training preferences
    preferred_modalities TEXT[],  -- ['strength_training', 'cardio', 'yoga', 'sports']
    disliked_exercises TEXT[],
    favorite_exercises TEXT[],

    -- Equipment
    available_equipment TEXT[],  -- ['barbell', 'dumbbells', 'kettlebells', 'bands', 'none']
    training_location VARCHAR(50) CHECK (training_location IN
        ('commercial_gym', 'home_gym', 'outdoor', 'hybrid')),

    -- Coaching style
    preferred_coaching_style VARCHAR(50) CHECK (preferred_coaching_style IN
        ('motivational', 'technical', 'scientific', 'balanced')),
    communication_frequency VARCHAR(50) CHECK (communication_frequency IN
        ('daily', 'per_workout', 'weekly')),

    -- Psychological
    motivation_type VARCHAR(50) CHECK (motivation_type IN ('intrinsic', 'extrinsic', 'mixed')),
    accountability_needs VARCHAR(50) CHECK (accountability_needs IN ('high', 'medium', 'low')),

    -- Nutrition
    dietary_restrictions TEXT[],
    food_allergies TEXT[],
    disliked_foods TEXT[],

    -- Notifications
    notification_preferences JSONB DEFAULT '{
        "workout_reminders": true,
        "progress_updates": true,
        "motivational_messages": true,
        "nutrition_reminders": true
    }',

    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_user_preferences_user_id ON user_preferences(user_id);

-- ============================================================================
-- EXERCISE LIBRARY
-- ============================================================================

CREATE TABLE exercises (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,

    -- Categorization
    category VARCHAR(50) CHECK (category IN
        ('strength', 'cardio', 'mobility', 'plyometric', 'sport_specific')),
    movement_pattern VARCHAR(50) CHECK (movement_pattern IN (
        'squat', 'hinge', 'push_horizontal', 'push_vertical',
        'pull_horizontal', 'pull_vertical', 'carry', 'rotation', 'gait'
    )),
    primary_muscles TEXT[] NOT NULL,
    secondary_muscles TEXT[],

    -- Requirements
    equipment_required TEXT[] NOT NULL,
    difficulty_level INTEGER CHECK (difficulty_level >= 1 AND difficulty_level <= 10),
    technical_complexity INTEGER CHECK (technical_complexity >= 1 AND technical_complexity <= 10),

    -- Biomechanics
    joint_actions JSONB,  -- [{"joint": "knee", "action": "flexion/extension"}]

    -- Safety
    contraindications TEXT[],
    precautions TEXT[],

    -- Variations
    easier_variations UUID[],  -- References to other exercise IDs
    harder_variations UUID[],
    alternative_exercises UUID[],

    -- Media
    video_url TEXT,
    image_urls TEXT[],

    -- Vector embedding for semantic search (using pgvector extension or stored externally)
    -- embedding_vector VECTOR(1536),  -- If using pgvector extension

    -- Metadata
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_exercises_name ON exercises USING gin(name gin_trgm_ops);
CREATE INDEX idx_exercises_category ON exercises(category);
CREATE INDEX idx_exercises_movement_pattern ON exercises(movement_pattern);
CREATE INDEX idx_exercises_equipment ON exercises USING gin(equipment_required);
CREATE INDEX idx_exercises_primary_muscles ON exercises USING gin(primary_muscles);

-- ============================================================================
-- TRAINING PROGRAMS
-- ============================================================================

CREATE TABLE training_programs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Program details
    name VARCHAR(255) NOT NULL,
    description TEXT,
    goal VARCHAR(100),

    -- Periodization
    periodization_type VARCHAR(50) CHECK (periodization_type IN
        ('linear', 'block', 'undulating', 'conjugate')),
    duration_weeks INTEGER CHECK (duration_weeks > 0),

    -- Schedule
    starts_at DATE NOT NULL,
    ends_at DATE NOT NULL,
    workouts_per_week INTEGER CHECK (workouts_per_week >= 1 AND workouts_per_week <= 7),
    estimated_duration_minutes INTEGER,

    -- Structure (stored as JSON for flexibility)
    phases JSONB,  -- Array of phase objects

    -- AI metadata
    generated_by_ai BOOLEAN DEFAULT FALSE,
    generation_prompt TEXT,
    llm_reasoning TEXT,
    llm_model_version VARCHAR(100),

    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    completion_percentage DECIMAL(5,2) DEFAULT 0,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT valid_dates CHECK (ends_at > starts_at)
);

CREATE INDEX idx_training_programs_user_id ON training_programs(user_id);
CREATE INDEX idx_training_programs_active ON training_programs(user_id, is_active);
CREATE INDEX idx_training_programs_dates ON training_programs(starts_at, ends_at);

CREATE TABLE workouts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    program_id UUID NOT NULL REFERENCES training_programs(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Scheduling
    week_number INTEGER NOT NULL CHECK (week_number > 0),
    workout_number INTEGER NOT NULL CHECK (workout_number > 0),
    target_date DATE NOT NULL,

    -- Details
    name VARCHAR(255) NOT NULL,
    description TEXT,
    estimated_duration_minutes INTEGER,

    -- Structure
    warmup JSONB,
    exercises JSONB NOT NULL,  -- Array of exercise prescriptions
    cooldown JSONB,

    -- Coaching
    coaching_notes TEXT,
    focus_areas TEXT[],

    -- Status
    is_completed BOOLEAN DEFAULT FALSE,
    completed_at TIMESTAMP WITH TIME ZONE,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_workouts_program_id ON workouts(program_id);
CREATE INDEX idx_workouts_user_id ON workouts(user_id);
CREATE INDEX idx_workouts_target_date ON workouts(target_date);
CREATE INDEX idx_workouts_user_date ON workouts(user_id, target_date);

-- ============================================================================
-- WORKOUT SESSIONS (Time-series data)
-- ============================================================================

CREATE TABLE workout_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    workout_id UUID REFERENCES workouts(id) ON DELETE SET NULL,
    program_id UUID REFERENCES training_programs(id) ON DELETE SET NULL,

    -- Timing
    started_at TIMESTAMP WITH TIME ZONE NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_minutes INTEGER GENERATED ALWAYS AS (
        EXTRACT(EPOCH FROM (completed_at - started_at)) / 60
    ) STORED,

    -- Pre-workout state (1-10 scale)
    pre_workout_readiness INTEGER CHECK (pre_workout_readiness >= 1 AND pre_workout_readiness <= 10),
    pre_workout_energy INTEGER CHECK (pre_workout_energy >= 1 AND pre_workout_energy <= 10),
    pre_workout_soreness INTEGER CHECK (pre_workout_soreness >= 1 AND pre_workout_soreness <= 10),
    pre_workout_motivation INTEGER CHECK (pre_workout_motivation >= 1 AND pre_workout_motivation <= 10),

    -- Post-workout state
    post_workout_rpe INTEGER CHECK (post_workout_rpe >= 1 AND post_workout_rpe <= 10),
    post_workout_satisfaction INTEGER CHECK (post_workout_satisfaction >= 1 AND post_workout_satisfaction <= 10),
    post_workout_notes TEXT,

    -- Completion
    is_complete BOOLEAN DEFAULT FALSE,
    completion_percentage DECIMAL(5,2) DEFAULT 0,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Convert to hypertable for time-series optimization
SELECT create_hypertable('workout_sessions', 'started_at');

CREATE INDEX idx_workout_sessions_user_id ON workout_sessions(user_id, started_at DESC);
CREATE INDEX idx_workout_sessions_workout_id ON workout_sessions(workout_id);

CREATE TABLE exercise_sets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES workout_sessions(id) ON DELETE CASCADE,
    exercise_id UUID NOT NULL REFERENCES exercises(id),

    set_number INTEGER NOT NULL CHECK (set_number > 0),
    set_type VARCHAR(50) CHECK (set_type IN
        ('working', 'warmup', 'drop', 'backoff', 'amrap')) DEFAULT 'working',

    -- Performance
    weight_kg DECIMAL(6,2) CHECK (weight_kg >= 0),
    reps_completed INTEGER CHECK (reps_completed >= 0),
    reps_prescribed INTEGER,

    -- Subjective
    rpe INTEGER CHECK (rpe >= 1 AND rpe <= 10),
    rir INTEGER CHECK (rir >= 0),  -- Reps in reserve

    -- Timing
    rest_duration_seconds INTEGER,
    tempo_actual VARCHAR(20),  -- e.g., "3-1-1-0"

    -- Quality
    form_score INTEGER CHECK (form_score >= 1 AND form_score <= 10),
    range_of_motion_percentage INTEGER CHECK (range_of_motion_percentage >= 0 AND range_of_motion_percentage <= 100),

    -- Metadata
    notes TEXT,
    completed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Convert to hypertable
SELECT create_hypertable('exercise_sets', 'completed_at');

CREATE INDEX idx_exercise_sets_session_id ON exercise_sets(session_id);
CREATE INDEX idx_exercise_sets_exercise_id ON exercise_sets(exercise_id, completed_at DESC);
CREATE INDEX idx_exercise_sets_user_exercise ON exercise_sets(
    (SELECT user_id FROM workout_sessions WHERE id = session_id),
    exercise_id,
    completed_at DESC
);

CREATE TABLE cardio_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES workout_sessions(id) ON DELETE CASCADE,

    activity_type VARCHAR(100) NOT NULL,  -- 'running', 'cycling', 'rowing', 'swimming'

    -- Duration & distance
    duration_minutes DECIMAL(6,2) NOT NULL,
    distance_km DECIMAL(6,2),

    -- Intensity
    avg_heart_rate INTEGER,
    max_heart_rate INTEGER,
    avg_pace_min_per_km DECIMAL(5,2),
    avg_power_watts INTEGER,

    -- Effort
    rpe INTEGER CHECK (rpe >= 1 AND rpe <= 10),

    -- Environmental
    indoor_outdoor VARCHAR(20) CHECK (indoor_outdoor IN ('indoor', 'outdoor')),
    temperature_celsius DECIMAL(4,1),

    completed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

SELECT create_hypertable('cardio_sessions', 'completed_at');

CREATE INDEX idx_cardio_sessions_session_id ON cardio_sessions(session_id);
CREATE INDEX idx_cardio_sessions_activity ON cardio_sessions(activity_type, completed_at DESC);

-- ============================================================================
-- PROGRESS & ANALYTICS
-- ============================================================================

CREATE TABLE performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,

    -- Volume metrics
    total_sets INTEGER DEFAULT 0,
    total_reps INTEGER DEFAULT 0,
    total_tonnage_kg DECIMAL(10,2) DEFAULT 0,

    -- By muscle group and pattern (JSONB for flexibility)
    volume_by_muscle_group JSONB DEFAULT '{}',
    volume_by_pattern JSONB DEFAULT '{}',

    -- Intensity
    avg_intensity_percentage DECIMAL(5,2),
    avg_rpe DECIMAL(4,2),

    -- Time
    total_training_minutes INTEGER DEFAULT 0,

    -- Compliance
    planned_workouts INTEGER DEFAULT 0,
    completed_workouts INTEGER DEFAULT 0,
    adherence_percentage DECIMAL(5,2) GENERATED ALWAYS AS (
        CASE
            WHEN planned_workouts > 0
            THEN (completed_workouts::DECIMAL / planned_workouts) * 100
            ELSE 0
        END
    ) STORED,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(user_id, date)
);

SELECT create_hypertable('performance_metrics', 'date');

CREATE INDEX idx_performance_metrics_user_id ON performance_metrics(user_id, date DESC);

CREATE TABLE strength_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    exercise_id UUID NOT NULL REFERENCES exercises(id),
    date DATE NOT NULL,

    estimated_1rm_kg DECIMAL(6,2) NOT NULL,
    calculation_method VARCHAR(50) CHECK (calculation_method IN
        ('tested', 'epley_formula', 'brzycki_formula', 'lombardi_formula')),

    -- Context
    bodyweight_kg DECIMAL(5,2),
    relative_strength DECIMAL(5,2) GENERATED ALWAYS AS (
        CASE
            WHEN bodyweight_kg > 0
            THEN estimated_1rm_kg / bodyweight_kg
            ELSE NULL
        END
    ) STORED,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(user_id, exercise_id, date)
);

SELECT create_hypertable('strength_progress', 'date');

CREATE INDEX idx_strength_progress_user_exercise ON strength_progress(user_id, exercise_id, date DESC);

CREATE TABLE recovery_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,

    -- HRV
    hrv_rmssd DECIMAL(6,2),
    hrv_trend VARCHAR(50) CHECK (hrv_trend IN ('above_baseline', 'normal', 'below_baseline')),

    -- Heart rate
    resting_heart_rate INTEGER,

    -- Sleep
    sleep_duration_hours DECIMAL(4,2),
    sleep_quality_score INTEGER CHECK (sleep_quality_score >= 1 AND sleep_quality_score <= 10),
    deep_sleep_minutes INTEGER,
    rem_sleep_minutes INTEGER,

    -- Subjective (1-10 scale)
    muscle_soreness INTEGER CHECK (muscle_soreness >= 1 AND muscle_soreness <= 10),
    energy_level INTEGER CHECK (energy_level >= 1 AND energy_level <= 10),
    stress_level INTEGER CHECK (stress_level >= 1 AND stress_level <= 10),
    mood_score INTEGER CHECK (mood_score >= 1 AND mood_score <= 10),

    -- Calculated readiness (0-100)
    readiness_score DECIMAL(5,2) CHECK (readiness_score >= 0 AND readiness_score <= 100),

    -- Source
    data_source VARCHAR(100),  -- 'manual', 'whoop', 'oura', 'apple_watch'

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(user_id, date)
);

SELECT create_hypertable('recovery_metrics', 'date');

CREATE INDEX idx_recovery_metrics_user_id ON recovery_metrics(user_id, date DESC);

CREATE TABLE nutrition_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,

    -- Macros
    calories DECIMAL(7,2),
    protein_g DECIMAL(6,2),
    carbs_g DECIMAL(6,2),
    fat_g DECIMAL(6,2),
    fiber_g DECIMAL(5,2),

    -- Hydration
    water_liters DECIMAL(4,2),

    -- Meals (structured data)
    meals JSONB,  -- Array of meal objects with timing and macros

    -- Adherence
    target_calories DECIMAL(7,2),
    target_protein_g DECIMAL(6,2),
    adherence_score DECIMAL(5,2),

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(user_id, date)
);

SELECT create_hypertable('nutrition_logs', 'date');

CREATE INDEX idx_nutrition_logs_user_id ON nutrition_logs(user_id, date DESC);

-- ============================================================================
-- AI & LLM INTEGRATION
-- ============================================================================

CREATE TABLE llm_conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    conversation_type VARCHAR(100) CHECK (conversation_type IN (
        'check_in', 'coaching', 'program_generation', 'adaptation',
        'nutrition_planning', 'form_feedback', 'motivation'
    )),

    -- Timing
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ended_at TIMESTAMP WITH TIME ZONE,

    -- Context
    context_data JSONB,  -- Relevant user data at conversation time

    -- Conversation
    messages JSONB NOT NULL,  -- Array of message objects

    -- Metadata
    model_used VARCHAR(100),
    total_tokens INTEGER,
    cost_usd DECIMAL(10,4),

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_llm_conversations_user_id ON llm_conversations(user_id, started_at DESC);
CREATE INDEX idx_llm_conversations_type ON llm_conversations(conversation_type);

CREATE TABLE ai_decisions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    decision_type VARCHAR(100) CHECK (decision_type IN (
        'program_adaptation', 'exercise_substitution', 'deload_recommendation',
        'volume_adjustment', 'intensity_adjustment', 'rest_recommendation'
    )),

    -- Input
    input_data JSONB NOT NULL,

    -- Decision
    decision TEXT NOT NULL,
    reasoning TEXT,
    confidence_score DECIMAL(5,2) CHECK (confidence_score >= 0 AND confidence_score <= 1),

    -- Method
    decision_method VARCHAR(50) CHECK (decision_method IN
        ('rule_based', 'ml_model', 'llm', 'hybrid')),
    model_version VARCHAR(100),

    -- Outcome tracking
    user_accepted BOOLEAN,
    user_feedback TEXT,
    outcome_tracked BOOLEAN DEFAULT FALSE,
    outcome_successful BOOLEAN,

    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ai_decisions_user_id ON ai_decisions(user_id, timestamp DESC);
CREATE INDEX idx_ai_decisions_type ON ai_decisions(decision_type);
CREATE INDEX idx_ai_decisions_method ON ai_decisions(decision_method);

CREATE TABLE prompt_templates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    version INTEGER NOT NULL,

    template TEXT NOT NULL,
    variables TEXT[],  -- List of variable names used in template

    -- Metadata
    use_case VARCHAR(100),
    model_optimized_for VARCHAR(100),

    -- A/B testing
    is_active BOOLEAN DEFAULT TRUE,
    performance_metrics JSONB,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(name, version)
);

CREATE INDEX idx_prompt_templates_name ON prompt_templates(name);
CREATE INDEX idx_prompt_templates_active ON prompt_templates(name, is_active);

-- ============================================================================
-- FUNCTIONS & TRIGGERS
-- ============================================================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply to relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_medical_profiles_updated_at BEFORE UPDATE ON medical_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_goals_updated_at BEFORE UPDATE ON user_goals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_preferences_updated_at BEFORE UPDATE ON user_preferences
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_training_programs_updated_at BEFORE UPDATE ON training_programs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_exercises_updated_at BEFORE UPDATE ON exercises
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to calculate readiness score
CREATE OR REPLACE FUNCTION calculate_readiness_score(
    p_hrv_rmssd DECIMAL,
    p_sleep_hours DECIMAL,
    p_sleep_quality INTEGER,
    p_soreness INTEGER,
    p_energy INTEGER,
    p_stress INTEGER,
    p_mood INTEGER,
    p_user_id UUID
) RETURNS DECIMAL AS $$
DECLARE
    hrv_baseline DECIMAL;
    hrv_score DECIMAL := 0;
    sleep_score DECIMAL := 0;
    wellness_score DECIMAL := 0;
    final_score DECIMAL;
BEGIN
    -- Get user's HRV baseline (30-day average)
    SELECT AVG(hrv_rmssd) INTO hrv_baseline
    FROM recovery_metrics
    WHERE user_id = p_user_id
      AND date >= CURRENT_DATE - INTERVAL '30 days'
      AND hrv_rmssd IS NOT NULL;

    -- HRV score (30% weight)
    IF p_hrv_rmssd IS NOT NULL AND hrv_baseline IS NOT NULL THEN
        hrv_score := LEAST(100, (p_hrv_rmssd / hrv_baseline) * 100) * 0.3;
    END IF;

    -- Sleep score (30% weight)
    IF p_sleep_hours IS NOT NULL AND p_sleep_quality IS NOT NULL THEN
        sleep_score := (
            (LEAST(p_sleep_hours / 8.0, 1.0) * 50) +
            (p_sleep_quality / 10.0 * 50)
        ) * 0.3;
    END IF;

    -- Wellness score (40% weight: energy, soreness, stress, mood)
    wellness_score := (
        (p_energy / 10.0 * 25) +
        ((11 - p_soreness) / 10.0 * 25) +  -- Invert soreness
        ((11 - p_stress) / 10.0 * 25) +    -- Invert stress
        (p_mood / 10.0 * 25)
    ) * 0.4;

    -- Combine scores
    final_score := hrv_score + sleep_score + wellness_score;

    RETURN ROUND(final_score, 2);
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View: User's current status
CREATE OR REPLACE VIEW user_current_status AS
SELECT
    u.id AS user_id,
    u.first_name,
    u.last_name,
    u.email,

    -- Latest biometrics
    (SELECT weight_kg FROM biometric_profiles
     WHERE user_id = u.id ORDER BY measured_at DESC LIMIT 1) AS current_weight_kg,
    (SELECT body_fat_percentage FROM biometric_profiles
     WHERE user_id = u.id ORDER BY measured_at DESC LIMIT 1) AS current_body_fat_pct,

    -- Current goal
    ug.primary_goal,
    ug.available_days_per_week,

    -- Active program
    tp.id AS active_program_id,
    tp.name AS active_program_name,
    tp.completion_percentage,

    -- Recent recovery
    rm.readiness_score AS latest_readiness_score,
    rm.date AS latest_recovery_date

FROM users u
LEFT JOIN user_goals ug ON u.id = ug.user_id AND ug.is_active = TRUE
LEFT JOIN training_programs tp ON u.id = tp.user_id AND tp.is_active = TRUE
LEFT JOIN LATERAL (
    SELECT readiness_score, date
    FROM recovery_metrics
    WHERE user_id = u.id
    ORDER BY date DESC
    LIMIT 1
) rm ON TRUE
WHERE u.is_active = TRUE;

-- View: Exercise performance history
CREATE OR REPLACE VIEW exercise_performance_history AS
SELECT
    es.exercise_id,
    e.name AS exercise_name,
    ws.user_id,
    DATE(es.completed_at) AS date,
    es.weight_kg,
    es.reps_completed,
    es.rpe,
    es.set_type,
    ROW_NUMBER() OVER (PARTITION BY es.exercise_id, ws.user_id ORDER BY es.completed_at DESC) AS recency_rank
FROM exercise_sets es
JOIN exercises e ON es.exercise_id = e.id
JOIN workout_sessions ws ON es.session_id = ws.id
WHERE es.set_type = 'working';

-- View: Weekly training volume
CREATE OR REPLACE VIEW weekly_training_volume AS
SELECT
    user_id,
    DATE_TRUNC('week', date) AS week_start,
    SUM(total_sets) AS weekly_sets,
    SUM(total_reps) AS weekly_reps,
    SUM(total_tonnage_kg) AS weekly_tonnage,
    AVG(avg_rpe) AS weekly_avg_rpe,
    SUM(total_training_minutes) AS weekly_training_minutes,
    AVG(adherence_percentage) AS weekly_adherence
FROM performance_metrics
GROUP BY user_id, DATE_TRUNC('week', date);

-- ============================================================================
-- SAMPLE DATA (for development)
-- ============================================================================

-- Insert sample exercises
INSERT INTO exercises (name, category, movement_pattern, primary_muscles, secondary_muscles,
                       equipment_required, difficulty_level, technical_complexity) VALUES
('Barbell Back Squat', 'strength', 'squat',
 ARRAY['quadriceps', 'glutes'], ARRAY['hamstrings', 'erectors', 'core'],
 ARRAY['barbell', 'rack'], 7, 8),

('Bench Press', 'strength', 'push_horizontal',
 ARRAY['chest', 'triceps'], ARRAY['front_delts'],
 ARRAY['barbell', 'bench'], 6, 6),

('Conventional Deadlift', 'strength', 'hinge',
 ARRAY['erectors', 'glutes', 'hamstrings'], ARRAY['lats', 'traps', 'forearms'],
 ARRAY['barbell'], 8, 9),

('Overhead Press', 'strength', 'push_vertical',
 ARRAY['front_delts', 'triceps'], ARRAY['upper_chest', 'core'],
 ARRAY['barbell'], 7, 7),

('Pull-up', 'strength', 'pull_vertical',
 ARRAY['lats', 'biceps'], ARRAY['mid_back', 'rear_delts'],
 ARRAY['pull_up_bar'], 7, 5),

('Romanian Deadlift', 'strength', 'hinge',
 ARRAY['hamstrings', 'glutes'], ARRAY['erectors', 'lats'],
 ARRAY['barbell'], 6, 7),

('Goblet Squat', 'strength', 'squat',
 ARRAY['quadriceps', 'glutes'], ARRAY['core'],
 ARRAY['dumbbell', 'kettlebell'], 4, 4),

('Push-up', 'strength', 'push_horizontal',
 ARRAY['chest', 'triceps'], ARRAY['front_delts', 'core'],
 ARRAY['none'], 3, 3);

COMMENT ON DATABASE postgres IS 'AI Fitness Coach Database - Production Schema';
