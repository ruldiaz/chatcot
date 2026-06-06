# Specification: Multi-Tenant RAG Chatbot Service

## 1. Project Overview
A scalable, modular SaaS platform that allows multiple clients (tenants) to upload their product inventory and deploy a web-based chatbot for automated quoting. The system uses Retrieval-Augmented Generation (RAG) to provide accurate price and product information based on the uploaded data.

## 2. Technical Stack (Free-Tier Optimized)
- **Backend:** Python + FastAPI (Modular & High Performance).
- **Orchestration:** LangChain (RAG management and tool integration).
- **LLM:** Google Gemini 1.5 Flash (via Google AI Studio - Free Tier).
- **Database (Auth & Metadata):** Supabase (PostgreSQL) - Free tier.
- **Vector Database:** ChromaDB (Self-hosted/Local for MVP) or Pinecone (Free Tier).
- **Frontend:** React + Tailwind CSS (Hosted on Vercel/Netlify).
- **Storage:** Supabase Storage (for inventory files).

## 3. Architecture & Multi-Tenancy
- **Isolation:** Logical Isolation using `tenant_id` in all database tables and vector metadata.
- **Authentication:** Supabase Auth (Email/Password, Social).
- **Data Ingestion:** File-based (CSV, MD, JSON). Each tenant has its own isolated "namespace" or metadata filter in the vector DB.

## 4. Implementation Phases

### Phase 1: Core Backend & Data Ingestion
- Setup FastAPI project structure.
- Implementation of the `FileProcessor` module:
    - Parser for `.md` and `.csv` files.
    - Logic for "Chunking" product rows.
- Integration with Vector DB (ChromaDB/Pinecone).
- **Goal:** Be able to upload a file and have it searchable via code.

### Phase 2: RAG Engine & LLM Integration
- Setup LangChain pipeline.
- Prompt Engineering for the "Quoting Agent" (handling currency, availability, and descriptions).
- Implementing the `ContextRetriever`: retrieves the most relevant products based on user query + `tenant_id`.
- **Goal:** Chat via terminal/API that provides correct prices from the inventory.

### Phase 3: Multi-Tenant API & Auth
- Integration with Supabase Auth.
- Middleware to extract and validate `tenant_id` from JWT.
- Database schema for Tenants, Inventories, and Chat Sessions.
- **Goal:** Secure API where User A cannot see User B's inventory.

### Phase 4: Frontend & Chat Widget
- Dashboard for file upload and inventory management.
- Embeddable chat interface (Web Widget).
- Basic UI for viewing chat history.
- **Goal:** Full web experience for the tenant and their end customers.

### Phase 5: Scalability & Commercialization
- Multi-file support.
- Chat analytics.
- Deployment to Production (Vercel + Cloud Run/Render).

## 5. Security & Constraints
- **Data Privacy:** Strict filtering by `tenant_id` at the database level.
- **Rate Limiting:** Protect the free tier LLM API usage.
- **Data Sanitization:** Validate all file uploads to prevent injection.

---
*Status: Phase 1 & 2 Completed. Phase 3 in progress (API initialized).*
