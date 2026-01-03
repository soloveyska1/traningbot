# API Specification - AI Fitness Coach

Base URL: `https://api.aifitnesscoach.com/v1`

## Authentication

All endpoints require authentication via JWT Bearer token unless marked as `[Public]`.

```
Authorization: Bearer <jwt_token>
```

## Core API Endpoints

### 1. Authentication & User Management

#### POST /auth/register
Register a new user account.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1990-05-15",
  "sex": "male",
  "timezone": "America/New_York"
}
```

**Response:** `201 Created`
```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe"
  },
  "token": "jwt_token",
  "onboarding_required": true
}
```

#### POST /auth/login
Authenticate user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response:** `200 OK`
```json
{
  "token": "jwt_token",
  "user": { /* user object */ },
  "expires_at": "2024-01-01T00:00:00Z"
}
```

#### GET /users/me
Get current user's profile.

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1990-05-15",
  "sex": "male",
  "subscription_tier": "premium",
  "onboarding_completed": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### PATCH /users/me
Update current user's profile.

**Request:**
```json
{
  "first_name": "Johnny",
  "timezone": "America/Los_Angeles"
}
```

**Response:** `200 OK` (returns updated user object)

---

### 2. Onboarding

#### POST /onboarding/medical-profile
Submit medical screening information.

**Request:**
```json
{
  "has_heart_condition": false,
  "has_high_blood_pressure": false,
  "has_joint_issues": true,
  "joint_issues": ["knee", "lower_back"],
  "previous_injuries": [
    {
      "type": "meniscus tear",
      "location": "right_knee",
      "date": "2022-03",
      "fully_recovered": true
    }
  ],
  "has_diabetes": false,
  "current_medications": [],
  "has_asthma": false,
  "cleared_by_physician": true
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "contraindicated_exercises": ["jump_squat", "box_jump"],
  "exercise_modifications": {
    "squat": "limit_depth_to_parallel",
    "lunge": "avoid_deep_ranges"
  },
  "risk_level": "moderate",
  "recommendations": [
    "Avoid high-impact exercises",
    "Focus on controlled movements"
  ]
}
```

#### POST /onboarding/fitness-assessment
Submit fitness assessment results.

**Request:**
```json
{
  "squat_1rm_kg": 100,
  "bench_press_1rm_kg": 80,
  "deadlift_1rm_kg": 120,
  "years_training_experience": 2.5,
  "experience_level": "intermediate",
  "vo2_max_estimated": 45,
  "bodyweight_squat_score": 7,
  "push_up_form_score": 8,
  "plank_duration_seconds": 90
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "assessment_summary": "You're at an intermediate level with solid fundamentals.",
  "strengths": ["Upper body strength", "Core stability"],
  "areas_for_improvement": ["Lower body strength relative to upper body"],
  "recommended_starting_point": "intermediate_strength_program"
}
```

#### POST /onboarding/goals
Set user goals and constraints.

**Request:**
```json
{
  "primary_goal": "strength",
  "goal_deadline": "2024-12-31",
  "target_squat_1rm_kg": 140,
  "target_bench_1rm_kg": 100,
  "target_deadlift_1rm_kg": 160,
  "available_days_per_week": 4,
  "session_duration_minutes": 90,
  "preferred_training_times": ["evening"]
}
```

**Response:** `201 Created`

#### POST /onboarding/preferences
Set training and coaching preferences.

**Request:**
```json
{
  "preferred_modalities": ["strength_training"],
  "available_equipment": ["barbell", "dumbbells", "rack", "bench"],
  "training_location": "commercial_gym",
  "preferred_coaching_style": "technical",
  "dietary_restrictions": ["vegetarian"],
  "notification_preferences": {
    "workout_reminders": true,
    "progress_updates": true,
    "motivational_messages": false
  }
}
```

**Response:** `201 Created`

#### POST /onboarding/complete
Generate initial training program and complete onboarding.

**Response:** `200 OK`
```json
{
  "program": { /* training program object */ },
  "message": "Your personalized program is ready!",
  "next_workout": { /* first workout object */ }
}
```

---

### 3. Training Programs

#### GET /programs
Get user's training programs.

**Query Parameters:**
- `status` (optional): `active`, `completed`, `archived`
- `limit` (optional): default 10
- `offset` (optional): default 0

**Response:** `200 OK`
```json
{
  "programs": [
    {
      "id": "uuid",
      "name": "12-Week Strength Building",
      "goal": "strength",
      "duration_weeks": 12,
      "starts_at": "2024-01-01",
      "ends_at": "2024-03-24",
      "is_active": true,
      "completion_percentage": 33.5,
      "workouts_per_week": 4
    }
  ],
  "total": 1
}
```

#### GET /programs/:id
Get specific training program details.

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "name": "12-Week Strength Building",
  "description": "Progressive strength program focusing on compound lifts",
  "goal": "strength",
  "periodization_type": "linear",
  "duration_weeks": 12,
  "workouts_per_week": 4,
  "phases": [
    {
      "phase_number": 1,
      "name": "Hypertrophy Foundation",
      "weeks": [1, 2, 3, 4],
      "focus": "volume_accumulation",
      "intensity_range": [65, 75],
      "rationale": "Build muscle base for subsequent strength phases"
    }
  ],
  "generated_by_ai": true,
  "llm_reasoning": "Based on your intermediate level and 4-day availability...",
  "starts_at": "2024-01-01",
  "ends_at": "2024-03-24",
  "is_active": true,
  "completion_percentage": 33.5
}
```

#### POST /programs/generate
Generate a new AI-powered training program.

**Request:**
```json
{
  "goal": "strength",
  "duration_weeks": 12,
  "workouts_per_week": 4,
  "custom_requirements": "Focus on powerlifting big 3"
}
```

**Response:** `201 Created` (returns program object)

#### POST /programs/:id/adapt
Request program adaptation based on current progress.

**Request:**
```json
{
  "reason": "plateau",
  "details": "Squat hasn't improved in 3 weeks",
  "user_feedback": "Feeling fatigued lately"
}
```

**Response:** `200 OK`
```json
{
  "adaptations": [
    {
      "type": "deload_week",
      "description": "Reduce volume by 40% next week",
      "rationale": "Signs of accumulated fatigue, deload will promote recovery"
    },
    {
      "type": "exercise_substitution",
      "old_exercise": "Back Squat",
      "new_exercise": "Front Squat",
      "rationale": "Variation to break through plateau"
    }
  ],
  "updated_program": { /* updated program object */ }
}
```

---

### 4. Workouts

#### GET /workouts
Get workouts for date range.

**Query Parameters:**
- `start_date` (required): YYYY-MM-DD
- `end_date` (required): YYYY-MM-DD
- `status` (optional): `pending`, `completed`, `skipped`

**Response:** `200 OK`
```json
{
  "workouts": [
    {
      "id": "uuid",
      "program_id": "uuid",
      "name": "Workout A: Upper Push",
      "target_date": "2024-01-15",
      "week_number": 3,
      "workout_number": 1,
      "estimated_duration_minutes": 75,
      "is_completed": false,
      "exercises": [
        {
          "exercise_id": "uuid",
          "exercise_name": "Bench Press",
          "order": 1,
          "sets": 4,
          "reps_range": [6, 8],
          "intensity_type": "percentage_1rm",
          "intensity_value": 80,
          "rest_seconds": 180,
          "coaching_cues": [
            "Retract shoulder blades",
            "Lower to mid-chest"
          ]
        }
      ],
      "coaching_notes": "Focus on bar path today"
    }
  ],
  "total": 1
}
```

#### GET /workouts/:id
Get specific workout details.

**Response:** `200 OK` (detailed workout object with all exercises)

#### GET /workouts/today
Get today's workout.

**Response:** `200 OK` (workout object or null if no workout scheduled)

#### GET /workouts/next
Get next scheduled workout.

**Response:** `200 OK`

---

### 5. Workout Sessions (Live Training)

#### POST /sessions/start
Start a workout session.

**Request:**
```json
{
  "workout_id": "uuid",
  "pre_workout_readiness": 7,
  "pre_workout_energy": 8,
  "pre_workout_soreness": 3,
  "pre_workout_motivation": 9
}
```

**Response:** `201 Created`
```json
{
  "session_id": "uuid",
  "workout": { /* workout object */ },
  "started_at": "2024-01-15T18:00:00Z",
  "ai_recommendation": "Your readiness is high, go for those prescribed weights!"
}
```

#### POST /sessions/:id/sets
Log a completed set.

**Request:**
```json
{
  "exercise_id": "uuid",
  "set_number": 1,
  "weight_kg": 80,
  "reps_completed": 8,
  "rpe": 7,
  "set_type": "working"
}
```

**Response:** `201 Created`
```json
{
  "set_id": "uuid",
  "feedback": "Great set! RPE matches prescription.",
  "next_set_recommendation": {
    "weight_kg": 80,
    "target_reps": 8,
    "rest_seconds": 180
  }
}
```

#### POST /sessions/:id/complete
Complete a workout session.

**Request:**
```json
{
  "post_workout_rpe": 8,
  "post_workout_satisfaction": 9,
  "post_workout_notes": "Felt strong today!"
}
```

**Response:** `200 OK`
```json
{
  "session_summary": {
    "duration_minutes": 72,
    "total_sets": 18,
    "total_tonnage_kg": 5240,
    "exercises_completed": 6,
    "completion_percentage": 100,
    "personal_records": [
      {
        "exercise": "Bench Press",
        "achievement": "New 8RM: 80kg"
      }
    ]
  },
  "ai_feedback": "Excellent workout! You exceeded volume targets by 5%...",
  "recovery_recommendations": [
    "Aim for 30g protein within 2 hours",
    "Get 8 hours of sleep tonight",
    "Light stretching recommended"
  ],
  "next_workout_preview": {
    "name": "Workout B: Lower Body",
    "scheduled_date": "2024-01-17"
  }
}
```

---

### 6. Progress Tracking

#### GET /progress/dashboard
Get comprehensive progress dashboard data.

**Query Parameters:**
- `period` (optional): `week`, `month`, `quarter`, `year`, `all_time` (default: month)

**Response:** `200 OK`
```json
{
  "period": "month",
  "goal_progress": {
    "primary_goal": "strength",
    "target_squat_1rm_kg": 140,
    "current_squat_1rm_kg": 115,
    "progress_percentage": 75,
    "projected_completion_date": "2024-11-15"
  },
  "strength_progress": [
    {
      "exercise": "Squat",
      "start_1rm_kg": 100,
      "current_1rm_kg": 115,
      "gain_kg": 15,
      "gain_percentage": 15
    }
  ],
  "body_composition": {
    "weight_start_kg": 78,
    "weight_current_kg": 80,
    "body_fat_start_pct": 16,
    "body_fat_current_pct": 15,
    "lean_mass_gain_kg": 3.5
  },
  "training_volume": {
    "total_sessions": 16,
    "total_sets": 288,
    "total_tonnage_kg": 83520,
    "avg_session_duration_minutes": 68
  },
  "adherence": {
    "planned_workouts": 16,
    "completed_workouts": 15,
    "adherence_percentage": 93.75,
    "current_streak": 8
  },
  "recovery_trends": {
    "avg_readiness_score": 78,
    "avg_sleep_hours": 7.5,
    "avg_hrv_rmssd": 62,
    "trend": "stable"
  },
  "ai_insights": [
    "You're ahead of schedule on squat progression",
    "Bench press is lagging - consider extra pressing volume",
    "Recovery metrics are solid, you can handle current volume"
  ]
}
```

#### GET /progress/strength
Get strength progression for specific exercises.

**Query Parameters:**
- `exercise_ids` (required): comma-separated UUIDs
- `start_date` (optional): YYYY-MM-DD
- `end_date` (optional): YYYY-MM-DD

**Response:** `200 OK`
```json
{
  "exercises": [
    {
      "exercise_id": "uuid",
      "exercise_name": "Squat",
      "data_points": [
        {
          "date": "2024-01-01",
          "estimated_1rm_kg": 100,
          "bodyweight_kg": 78,
          "relative_strength": 1.28
        },
        {
          "date": "2024-01-15",
          "estimated_1rm_kg": 115,
          "bodyweight_kg": 80,
          "relative_strength": 1.44
        }
      ],
      "overall_trend": "increasing",
      "rate_of_change_kg_per_week": 1.07
    }
  ]
}
```

#### GET /progress/body-composition
Get body composition history.

**Response:** `200 OK`
```json
{
  "measurements": [
    {
      "date": "2024-01-01",
      "weight_kg": 78,
      "body_fat_percentage": 16,
      "lean_body_mass_kg": 65.5
    }
  ],
  "trends": {
    "weight_trend": "increasing",
    "body_fat_trend": "decreasing",
    "lean_mass_trend": "increasing"
  }
}
```

---

### 7. Daily Check-ins

#### POST /checkins/morning
Submit morning readiness check-in.

**Request:**
```json
{
  "date": "2024-01-15",
  "sleep_hours": 7.5,
  "sleep_quality": 8,
  "muscle_soreness": 4,
  "energy_level": 7,
  "stress_level": 5,
  "mood_score": 8,
  "notes": "Feeling good, slight leg soreness from Monday"
}
```

**Response:** `200 OK`
```json
{
  "readiness_score": 82,
  "ai_response": "Good morning! Your readiness score is 82/100 - you're well-recovered. Today's lower body workout looks perfect. That leg soreness is expected from Monday's squats and should be gone by warmup.",
  "workout_recommendation": "proceed_as_planned",
  "todays_workout": { /* workout object */ }
}
```

#### POST /checkins/conversation
Have a conversational check-in with AI coach.

**Request:**
```json
{
  "message": "I'm feeling really tired today, not sure I can do the full workout",
  "context": "pre_workout"
}
```

**Response:** `200 OK`
```json
{
  "ai_response": "I hear you. Let's adjust - how about we reduce the volume by 25% today? You'll still get quality work in without digging a deeper hole. Sometimes the best training is knowing when to dial it back. Sound good?",
  "suggested_adjustments": [
    {
      "type": "volume_reduction",
      "amount": 25,
      "exercises_affected": "all"
    }
  ],
  "conversation_id": "uuid"
}
```

#### GET /checkins/history
Get check-in history.

**Query Parameters:**
- `start_date`, `end_date`, `type` (morning/evening/conversation)

**Response:** `200 OK`

---

### 8. Exercises

#### GET /exercises [Public]
Search exercises.

**Query Parameters:**
- `query` (optional): search term
- `category` (optional): strength, cardio, mobility
- `movement_pattern` (optional): squat, hinge, etc.
- `equipment` (optional): comma-separated equipment types
- `difficulty_min`, `difficulty_max` (optional): 1-10
- `limit`, `offset` (optional)

**Response:** `200 OK`
```json
{
  "exercises": [
    {
      "id": "uuid",
      "name": "Barbell Back Squat",
      "category": "strength",
      "movement_pattern": "squat",
      "primary_muscles": ["quadriceps", "glutes"],
      "equipment_required": ["barbell", "rack"],
      "difficulty_level": 7,
      "video_url": "https://...",
      "description": "..."
    }
  ],
  "total": 1
}
```

#### GET /exercises/:id [Public]
Get exercise details.

**Response:** `200 OK` (detailed exercise object with videos, cues, etc.)

#### POST /exercises/:id/alternatives
Get alternative exercises based on constraints.

**Request:**
```json
{
  "reason": "no_equipment",
  "available_equipment": ["dumbbells"],
  "user_limitations": ["knee_pain"]
}
```

**Response:** `200 OK`
```json
{
  "alternatives": [
    {
      "exercise_id": "uuid",
      "exercise_name": "Dumbbell Goblet Squat",
      "similarity_score": 0.85,
      "why_recommended": "Same movement pattern, uses available equipment, reduced knee stress"
    }
  ]
}
```

---

### 9. Nutrition

#### POST /nutrition/calculate-macros
Calculate macro targets.

**Request:**
```json
{
  "goal": "muscle_gain",
  "activity_level": "very_active",
  "dietary_preference": "vegetarian"
}
```

**Response:** `200 OK`
```json
{
  "tdee": 2800,
  "target_calories": 3000,
  "protein_g": 180,
  "carbs_g": 375,
  "fat_g": 83,
  "rationale": "Your TDEE is ~2800 cal. Adding 200 cal surplus for muscle gain..."
}
```

#### POST /nutrition/meal-plan
Generate AI meal plan.

**Request:**
```json
{
  "days": 7,
  "meals_per_day": 4,
  "dietary_restrictions": ["vegetarian"],
  "budget": "moderate",
  "cooking_skill": "intermediate"
}
```

**Response:** `200 OK`
```json
{
  "meal_plan": {
    "monday": [
      {
        "meal": "breakfast",
        "name": "High-Protein Oatmeal Bowl",
        "calories": 520,
        "protein_g": 35,
        "carbs_g": 65,
        "fat_g": 12,
        "ingredients": [...],
        "instructions": "...",
        "prep_time_minutes": 10
      }
    ]
  }
}
```

#### POST /nutrition/log
Log daily nutrition.

**Request:**
```json
{
  "date": "2024-01-15",
  "calories": 2850,
  "protein_g": 175,
  "carbs_g": 320,
  "fat_g": 85,
  "meals": [...]
}
```

**Response:** `201 Created`

---

### 10. Recovery & Wearables

#### POST /recovery/sync
Sync data from wearable device.

**Request:**
```json
{
  "source": "whoop",
  "data": {
    "date": "2024-01-15",
    "hrv_rmssd": 65,
    "resting_heart_rate": 52,
    "sleep_duration_hours": 7.5,
    "deep_sleep_minutes": 90,
    "rem_sleep_minutes": 105
  }
}
```

**Response:** `200 OK`
```json
{
  "readiness_score": 85,
  "insights": [
    "HRV is above your baseline - excellent recovery",
    "Sleep quality was good with adequate deep sleep"
  ]
}
```

#### GET /recovery/trends
Get recovery trends.

**Query Parameters:**
- `start_date`, `end_date`, `metrics` (comma-separated)

**Response:** `200 OK`

---

### 11. AI Coach

#### POST /ai/ask
Ask AI coach a question.

**Request:**
```json
{
  "question": "Should I do cardio on rest days?",
  "context": "general_advice"
}
```

**Response:** `200 OK`
```json
{
  "answer": "Light cardio on rest days can actually aid recovery by promoting blood flow. I'd recommend 20-30 minutes of low-intensity work like walking or cycling. Keep your heart rate below 130 bpm. This is called 'active recovery' and it can help reduce soreness without interfering with your strength gains.",
  "references": [...],
  "follow_up_questions": [
    "What heart rate should I target?",
    "How often should I do active recovery?"
  ]
}
```

#### POST /ai/analyze-form
Submit exercise form video for AI analysis.

**Request:** `multipart/form-data`
- `video`: video file
- `exercise_id`: UUID
- `set_details`: JSON with weight, reps, etc.

**Response:** `200 OK`
```json
{
  "form_score": 7,
  "analysis": {
    "strengths": [
      "Good depth on squats",
      "Neutral spine maintained"
    ],
    "areas_for_improvement": [
      "Knees caving slightly inward (valgus) on ascent",
      "Bar path not fully vertical"
    ],
    "recommendations": [
      "Focus on pushing knees out during ascent",
      "Cue: 'Spread the floor with your feet'",
      "Consider reducing weight by 10% to perfect technique"
    ]
  },
  "video_url_with_annotations": "https://..."
}
```

---

### 12. Notifications & Reminders

#### GET /notifications
Get user notifications.

**Response:** `200 OK`
```json
{
  "notifications": [
    {
      "id": "uuid",
      "type": "workout_reminder",
      "title": "Workout in 1 hour",
      "message": "Lower Body day - let's crush it!",
      "created_at": "2024-01-15T17:00:00Z",
      "is_read": false
    }
  ]
}
```

#### PATCH /notifications/:id/read
Mark notification as read.

**Response:** `200 OK`

---

## WebSocket API

For real-time workout tracking and live form feedback.

### Connection
```
wss://api.aifitnesscoach.com/v1/ws?token=<jwt_token>
```

### Events

#### Client → Server

**start_set**
```json
{
  "event": "start_set",
  "session_id": "uuid",
  "exercise_id": "uuid",
  "set_number": 1
}
```

**complete_set**
```json
{
  "event": "complete_set",
  "session_id": "uuid",
  "exercise_id": "uuid",
  "set_number": 1,
  "weight_kg": 80,
  "reps_completed": 8,
  "rpe": 7
}
```

**live_form_frame** (for real-time form analysis)
```json
{
  "event": "live_form_frame",
  "session_id": "uuid",
  "exercise_id": "uuid",
  "frame_data": "base64_encoded_image"
}
```

#### Server → Client

**rest_timer**
```json
{
  "event": "rest_timer",
  "seconds_remaining": 120
}
```

**form_feedback**
```json
{
  "event": "form_feedback",
  "rep_number": 3,
  "feedback": "Good depth, watch knee valgus",
  "severity": "minor"
}
```

**ai_encouragement**
```json
{
  "event": "ai_encouragement",
  "message": "Halfway through! Keep that form tight."
}
```

---

## Rate Limiting

- **Free tier**: 100 requests/hour
- **Premium tier**: 1000 requests/hour
- **Elite tier**: 10000 requests/hour

Rate limit headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 847
X-RateLimit-Reset: 1642099200
```

---

## Error Responses

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "weight_kg",
      "issue": "Must be greater than 0"
    }
  }
}
```

### Error Codes
- `AUTHENTICATION_ERROR`: Invalid or expired token
- `AUTHORIZATION_ERROR`: Insufficient permissions
- `VALIDATION_ERROR`: Invalid request data
- `NOT_FOUND`: Resource not found
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `INTERNAL_ERROR`: Server error
- `AI_SERVICE_ERROR`: LLM/AI service unavailable

---

## Pagination

Endpoints returning lists support pagination:

**Request:**
```
GET /workouts?limit=20&offset=40
```

**Response:**
```json
{
  "data": [...],
  "pagination": {
    "total": 156,
    "limit": 20,
    "offset": 40,
    "has_more": true
  }
}
```

---

## Versioning

API version is in the URL: `/v1/`

Breaking changes will increment the version number. The current version (v1) will be supported for at least 12 months after v2 is released.

---

## SDK Support

Official SDKs available for:
- JavaScript/TypeScript (`@aifitnesscoach/sdk-js`)
- Python (`aifitnesscoach-sdk`)
- Swift (iOS) (`AiFitnessCoachSDK`)
- Kotlin (Android) (`com.aifitnesscoach:sdk`)

Example usage (JavaScript):
```javascript
import { AiFitnessCoach } from '@aifitnesscoach/sdk-js';

const client = new AiFitnessCoach({ apiKey: 'your_api_key' });

// Start workout session
const session = await client.sessions.start({
  workoutId: 'workout_uuid',
  preWorkoutReadiness: 8
});

// Log a set
await client.sessions.logSet(session.id, {
  exerciseId: 'exercise_uuid',
  setNumber: 1,
  weightKg: 80,
  repsCompleted: 8,
  rpe: 7
});

// Complete session
const summary = await client.sessions.complete(session.id, {
  postWorkoutRpe: 8,
  satisfaction: 9
});
```
