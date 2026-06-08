# AI Recipe Finder - Long-Term Project Memory

## Purpose

This document captures all critical architectural decisions, implementation status, conventions, assumptions, design rationale, AI architecture, database schema, API behavior, enrichment pipeline, recommendation strategy, RAG design, agent responsibilities, and roadmap decisions made throughout project development.

This file should be treated as the authoritative project memory for future conversations.

---

# Project Overview

## Project Name

AI Recipe Finder

## Goal

Build an AI-powered recipe discovery platform that allows users to:

- Search recipes using natural language.
- Discover recipes based on available ingredients.
- Receive personalized recommendations.
- Explore similar recipes.
- Interact with an AI cooking assistant.
- Benefit from preference learning and cooking memory.
- Generate recipe insights and trends.

---

# Success Metrics

The project is considered successful if it achieves:

- Faster recipe discovery.
- Reduced search effort.
- Improved user satisfaction.
- Accurate ingredient matching.
- Relevant recipe recommendations.
- Improved search quality.
- Better recipe organization.
- Personalized user experience.
- Increased user engagement.

---

# Core Technology Stack

Backend:

- FastAPI

Database:

- PostgreSQL

ORM:

- SQLAlchemy

Authentication:

- JWT Access Tokens
- JWT Refresh Tokens

Password Hashing:

- Argon2

LLM:

- Qwen3-Coder 30B

Embeddings:

- SentenceTransformer
- all-MiniLM-L6-v2

Vector Database:

- Pinecone

Cache:

- Redis (planned)

Frontend:

- Next.js

---

# Final System Architecture

Next.js UI
↓
JWT Authentication
↓
FastAPI APIs
↓
Request Context Manager
↓
Orchestrator Agent
├── Search Agent
├── Recommendation Agent
├── Cooking Assistant Agent
└── Memory Agent
↓
Service Layer
↓
Repository Layer
↓
PostgreSQL / Pinecone / Redis

---

# Architectural Principles

## Principle 1

Agents never access databases directly.

Bad:

Agent → PostgreSQL

Good:

Agent → Service → Repository → Database

---

## Principle 2

Orchestrator Agent only routes.

Responsibilities:

- Intent detection
- Context creation
- Agent selection

Never:

- Query database
- Query Pinecone
- Query Redis

---

## Principle 3

Services contain business logic.

Examples:

SearchService
RecommendationService
PreferenceService
CookingService

---

## Principle 4

Repositories only perform data access.

No business logic.

---

## Principle 5

PostgreSQL is source of truth.

Redis is cache only.

---

# Database Design

## Users

Purpose:

Authentication and authorization.

Fields:

- id
- email
- username
- hashed_password
- is_active
- is_admin
- created_at
- updated_at

---

## Recipes

Purpose:

Central recipe catalog.

Fields:

- id
- recipe_name
- slug
- cuisine
- cuisine_confidence
- cuisine_path
- meal_type
- difficulty
- prep_time
- cook_time
- total_time
- servings
- ingredients
- directions
- rating
- url
- nutrition
- summary
- embedding_id
- normalized_ingredients
- search_tags
- created_at
- updated_at

---

## Favorites

Purpose:

Current favorite state.

Fields:

- id
- user_id
- recipe_id
- created_at

Constraint:

Unique(user_id, recipe_id)

---

## Interactions

Purpose:

Track authenticated recipe views.

Fields:

- id
- user_id
- recipe_id
- view_count
- first_viewed_at
- last_viewed_at

Rules:

One row per:

user_id + recipe_id

Refreshes should not increase views.

30-minute cooldown.

---

## Search Logs

Purpose:

Track searches.

Fields:

- id
- user_id (nullable)
- query
- search_count
- first_searched_at
- last_searched_at

Rules:

Anonymous searches allowed.

Same normalized query increments count.

No duplicate rows.

---

## User Preferences

Purpose:

Centralized cooking memory.

Fields:

- id
- user_id
- preference_type
- preference_value
- score

Unique:

(user_id, preference_type, preference_value)

---

# User Preference Learning

## Preference Types

Cuisine

Examples:

Indian
Italian
Mexican

Meal Type

Examples:

Breakfast
Lunch
Dinner

Difficulty

Examples:

Easy
Medium
Hard

Cooking Time

Examples:

Quick
Moderate
Long

Ingredients

Examples:

Chicken
Rice
Garlic

Nutrition

Examples:

High Protein
Low Carb

Intent

Examples:

Healthy
Vegetarian
Beginner Friendly

---

## Scoring

View

+1

Search

+3

Favorite

+10

Cooked

+20 (future)

---

## Decay

Nightly:

score \*= 0.98

---

# Favorites Decision

Favorite means:

Strong positive signal.

Removing favorite:

Should reduce future preference contribution.

Should NOT erase preference history entirely.

Views and searches still contribute.

---

# Recipe Data Pipeline

## Original Dataset

recipes.csv

Approximately:

- 1089 rows
- ~15 columns

---

## Cleaning Pipeline

1. Check null rows.
2. Remove rows with null values.
3. Check unique cuisines.
4. Remove duplicate recipe names.
5. Create balanced dataset.

---

## Working Dataset

balanced_80_recipes.csv

Chosen because:

- Faster development
- Faster LLM enrichment
- Easier demo

Backup database still exists.

---

# Recipe Enrichment

Generated Fields

## Cuisine

Generated using Qwen.

Uses:

- recipe name
- ingredients
- directions
- cuisine_path

Cuisine path acts as indirect hint.

---

## Meal Type

Generated using Qwen.

Allowed:

- Breakfast
- Lunch
- Dinner
- Snacks
- Other

---

## Summary

Generated using Qwen.

Style:

"Quick and beginner-friendly chicken recipe that can be prepared in under 25 minutes using common pantry ingredients."

---

## Normalized Ingredients

Purpose:

Ingredient matching.

Examples:

"2 tbsp olive oil"

↓

"olive oil"

"500g chicken breast"

↓

"chicken"

---

## Search Tags

Controlled vocabulary only.

Allowed:

quick
moderate
long-cook

easy
medium
hard

vegetarian
vegan

healthy
comfort-food
meal-prep
party-food

beginner-friendly
family-friendly
kid-friendly

breakfast
lunch
dinner
snack

high-protein
low-carb
low-fat
high-fiber
low-sodium

---

# Nutrition Usage

Nutrition already exists.

Should generate deterministic tags.

Rules:

Protein >= 20g
→ high-protein

Carbs <= 20g
→ low-carb

Fat <= 10g
→ low-fat

Fiber >= 5g
→ high-fiber

Sodium <= 140mg
→ low-sodium

Do not use LLM for these.

---

# Embeddings

Model:

SentenceTransformer

all-MiniLM-L6-v2

Dimension:

384

---

## Embedding Content

Final version should use:

- recipe_name
- summary
- cuisine
- meal_type
- difficulty
- normalized_ingredients
- search_tags

---

## Embedding ID

Stored in recipe table.

Format:

recipe\_<uuid>\_v1

Purpose:

Versioning.

Future:

recipe\_<uuid>\_v2

when re-embedded.

---

# Pinecone Strategy

Two logical knowledge domains.

## Recipe Embeddings

Used for:

- Search
- Recommendations
- Similar recipes

---

## Cooking Knowledge Embeddings

Used for:

- Food safety
- Techniques
- Substitutions
- Cuisine knowledge

---

# Search Architecture

Natural Language Search

Examples:

"I want something quick with chicken."

"Healthy vegetarian dinner."

Pipeline:

Query
↓
Embedding
↓
Pinecone Candidates
↓
Metadata Boost
↓
Preference Boost
↓
Final Ranking

---

# Ingredient Search

Example:

Rice + Garlic

System should:

- Find matching recipes.
- Calculate matching ingredients.
- Calculate missing ingredients.
- Calculate match percentage.
- Rank recipes.

Primary source:

normalized_ingredients

Not embeddings.

---

# Similar Recipes

Flow:

Recipe
↓
Embedding
↓
Pinecone Similarity
↓
Fetch Recipes

No LLM required.

---

# Recommendation Architecture

Final Flow

User
↓
Recommendation Agent
↓
Recommendation Service
↓
Candidate Generation
↓
Scoring
↓
History Filtering
↓
Diversity
↓
Exploration
↓
Final Recommendations

---

## Recommendation Inputs

Favorites

Search History

Interactions

Preferences

Embeddings

---

# Agent Architecture

## Base Agent

Shared interface.

---

## Orchestrator Agent

Responsibilities:

- Intent detection
- Routing
- Context creation
- Agent selection

---

## Search Agent

Uses:

SearchService

Responsibilities:

- Recipe discovery
- Ingredient search

---

## Recommendation Agent

Uses:

RecommendationService

Responsibilities:

- Personalized recommendations
- Similar recipes

---

## Cooking Assistant Agent

Uses:

CookingService

Responsibilities:

- Recipe help
- Cooking guidance
- Knowledge retrieval

---

## Memory Agent

Uses:

MemoryService

Responsibilities:

- User preference retrieval
- User profile construction

---

# Request Context

Per-request state.

Fields:

- request_id
- user_id
- query
- intent
- user_profile
- search_results
- recommendations

Lifecycle:

Request Start
↓
Agents Update Context
↓
Response Generated
↓
Destroyed

---

# Redis Strategy

General Cache

Example:

"What are root vegetables?"

---

User Cache

Example:

"Suggest dinner"

---

Context Cache

Example:

"Should I add more salt?"

---

Trending Recipes Cache

Stores:

Popular recipes

Trending searches

Trending cuisines

---

# Background Processing

Safe Background Tasks

- Interaction tracking
- Search logging
- Preference updates

Future Scheduled Jobs

- Analytics aggregation
- Recommendation refresh
- Embedding regeneration

Not FastAPI background tasks:

- Large imports
- Large enrichment jobs
- Large analytics jobs

---

# Analytics

Planned Insights

- Most searched ingredients
- Popular cuisines
- Trending recipe categories
- Trending searches
- Top recipes

---

# API Design Conventions

Use slug externally.

Use UUID internally.

---

Errors:

Always:

{
"error": "message"
}

---

Authorization:

Users:

Own resources only.

Admins:

Any resource.

---

# Known Decisions

Refresh should NOT count as a view.

Anonymous recipe views are NOT tracked.

Anonymous searches ARE tracked.

No click_count.

Only view_count.

Favorites use hard delete.

Favorites are strong preference signals.

---

# Current Status Snapshot

Completed:

- Database setup
- User model
- Recipe model
- Favorite model
- Authentication
- Authorization
- Recipe ingestion
- Cuisine classification
- Meal type generation
- Summary generation
- Pinecone integration
- Recipe embeddings
- Favorite system design
- Preference design
- Agent architecture design
- RAG architecture design

In Progress:

- normalized_ingredients
- search_tags

Remaining:

- Interaction implementation
- Search logs
- User preferences
- Search service
- Recommendation service
- Assistant service
- Agents
- RAG retriever
- Analytics
- Frontend integration

---

# Final Priority Order

1. Finish normalized_ingredients.
2. Finish search_tags.
3. Regenerate embeddings.
4. Implement interactions.
5. Implement preferences.
6. Implement Search Agent.
7. Implement Recommendation Agent.
8. Implement Memory Agent.
9. Implement Cooking Assistant Agent.
10. Implement RAG.
11. Implement analytics.
12. End-to-end testing.

---

# Non-Negotiable Requirements

The final submission must demonstrate:

- Agent architecture.
- Request context management.
- Natural language search.
- Ingredient understanding.
- Personalized recommendations.
- Similar recipes.
- Cooking assistant.
- RAG retrieval.
- User preference memory.

These are core project evaluation criteria.
