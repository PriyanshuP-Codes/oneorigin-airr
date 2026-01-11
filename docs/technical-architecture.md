# OneOrigin Airr
## Technical Architecture & System Overview


Status: MVP / Internal Prototype
Prepared by: Priyanshu Pathak

1. System Overview

OneOrigin Airr is a modular, AI-driven sales intelligence platform designed for higher-education institutions.
The system automates lead discovery, research, proposal generation, and sales intelligence using a combination of:

Streamlit-based UI applications

n8n workflows for orchestration

Large Language Models (LLMs) for reasoning and content generation

Supabase for persistence and live data exchange

The platform is currently composed of two independent but complementary systems, planned to be merged into a unified pipeline.

2. High-Level Architecture
Components

Frontend / Orchestrator

Streamlit applications (Project-1 & Project-2)

AI Orchestration Layer

n8n workflows with AI agents

AI Reasoning Layer

Google Gemini chat models

Persistence Layer

Supabase (Postgres)

External Intelligence Tools

Search APIs (via n8n tools)

Email drafting (Gmail node)

3. Project-1: Sales Intelligence & Proposal Engine
Purpose

Project-1 focuses on sales enablement, including:

AI-generated proposals

Personalized outreach emails

Lead intelligence visualization

Confidence scoring & analytics

Key Modules

Sales Architect
Generates AI-driven proposals based on CRM context and strategic constraints.

Lead Hunter (Exploratory)
Performs market scanning and opportunity mapping.

Pipeline Analytics
Visualizes funnel health, deal velocity, and revenue forecasts.

Strategic Assistant
Conversational AI for objections, strategy, and deal support.

Data Flow

User interacts with Streamlit UI

Streamlit shapes prompts and constraints

Payload sent to n8n via Webhook

n8n routes request using a Switch node

AI Agent executes:

reasoning

optional search enrichment

Response returned to Streamlit

Output rendered as:

proposal markdown

email draft

PDF (optional)

Key Design Choice

The Streamlit app does not perform AI inference locally.
All intelligence is delegated to n8n agents, keeping the frontend lightweight.

4. Project-2: Lead Acquisition Engine
Purpose

Project-2 is a dedicated lead discovery and enrichment system designed to:

scan regions

identify institutions

enrich contacts

score leads

persist results

Modes

Simulation Mode

Local Python-based mock data

Production Mode

n8n + Supabase

Data Flow (Production)

User triggers scan from Streamlit

Webhook triggers n8n workflow

n8n performs:

university discovery

iterative enrichment (loop)

AI-based reasoning & scoring

Results written to Supabase table

Streamlit polls Supabase for live updates

Why Separate?

This separation allows:

scalable lead generation

independent iteration

reuse of lead data across other systems

5. n8n as Orchestration Layer

n8n functions as the central brain of the system.

Responsibilities

Request routing

AI agent execution

Tool calling (search, enrichment)

Iterative loops

Error handling & fallbacks

External system integration (email, database)

Benefits

Visual debuggability

Easy agent iteration

Non-blocking frontend

Vendor-agnostic AI design

6. AI Layer (High-Level)

Uses Google Gemini chat models

Deployed via n8n AI Agent nodes

Responsible for:

reasoning

content generation

lead qualification

confidence scoring

Prompt logic is structured and injected dynamically based on task context.

Prompt iteration is ongoing and intentionally abstracted from the UI layer to allow independent evolution of AI behavior.

7. Persistence Layer (Supabase)
Usage

Stores discovered leads

Acts as a live data bridge between:

n8n workflows

Streamlit UI

Benefits

Real-time visibility

Decoupled execution

Simple operational model

8. Current Limitations (Known & Accepted)

Hardcoded credentials (to be moved to environment variables)

Limited auth / role management

No queue-based async processing

Not yet horizontally scalable

Prototype-level error handling

These are acceptable tradeoffs for the current MVP / internal prototype stage.

These limitations are intentional at the prototype stage and will be addressed during production hardening.

9. Planned Consolidation

Planned next phase:

Merge Project-1 and Project-2 into a unified Airr Core

Shared Supabase schema

Centralized orchestration workflows

Modular service-based repo structure

10. Summary

OneOrigin Airr demonstrates:

clear separation of concerns

scalable AI orchestration

strong system-level thinking

production-aligned architecture, even at MVP stage

The platform is intentionally modular, allowing rapid iteration without locking into premature infrastructure complexity.