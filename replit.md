# Overview

This is an AI-powered document editor built with LangGraph that implements the core philosophy of "documents as data". The application transforms documents into structured JSON trees enabling sophisticated AI operations, semantic understanding, and intelligent content manipulation. It features a React frontend with TiptapEditor for rich text editing and a FastAPI backend with PostgreSQL for data persistence.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: React 19 with TypeScript for type safety and modern development
- **Editor**: TiptapEditor providing rich text editing capabilities with markdown support
- **Styling**: Tailwind CSS for utility-first styling with custom design system
- **Build Tool**: Vite for fast development and optimized builds
- **State Management**: React hooks for local state, API calls for server state
- **Layout**: Three-column design (document library, editor, AI chat panel)

## Backend Architecture
- **Framework**: FastAPI for high-performance async API development
- **AI Engine**: LangGraph for orchestrating complex AI workflows and document operations
- **Document Processing**: Custom parser converting markdown/plain text to structured JSON trees
- **Data Models**: Pydantic models defining document nodes, operations, and AI interactions
- **Architecture Pattern**: Service-oriented with clear separation between API, services, and data layers

## Data Storage
- **Primary Database**: PostgreSQL with asyncpg driver for async operations
- **ORM**: SQLAlchemy 2.0 with async support for database operations
- **Data Structure**: JSONB fields for storing document trees enabling efficient JSON queries
- **Migration**: Alembic for database schema versioning and migrations
- **Key Tables**: documents (main content), operation_logs (change tracking), ai_operations (AI history)

## AI Capabilities
- **LLM Integration**: Support for OpenAI and Anthropic models via LangChain
- **Atomic Operations**: Modular AI functions (summarize, expand, refine, generate titles)
- **Workflow Orchestration**: LangGraph state machines for complex document processing
- **Context Management**: Smart context window handling for large documents
- **Operation Tracking**: Complete audit trail of AI modifications and user interactions

## Document Processing
- **Parser Engine**: Converts various formats (markdown, plain text) into structured JSON trees
- **Node Operations**: Zero-cost tree manipulation (move, insert, delete, update)
- **Tree Structure**: Hierarchical document representation with metadata and AI annotations
- **Version Control**: Document versioning with change tracking and rollback capabilities

# External Dependencies

## AI Services
- **OpenAI API**: Primary LLM provider for document operations (GPT-4)
- **Anthropic API**: Alternative LLM provider (Claude) for diverse AI capabilities
- **LangChain**: Abstraction layer for LLM interactions and prompt management
- **LangGraph**: Workflow orchestration for complex multi-step AI operations

## Database & Storage
- **PostgreSQL**: Primary database with JSONB support for document trees
- **asyncpg**: High-performance async PostgreSQL driver
- **SQLAlchemy**: ORM with async support for database operations
- **Alembic**: Database migration and schema management tool

## Frontend Libraries
- **TipTap**: Rich text editor framework with React integration
- **Lucide React**: Icon library for consistent UI elements
- **Axios**: HTTP client for API communication with interceptors
- **Tailwind CSS**: Utility-first CSS framework with custom design tokens

## Development Tools
- **Vite**: Fast build tool with hot module replacement
- **TypeScript**: Type safety and enhanced developer experience
- **ESLint**: Code quality and consistency enforcement
- **Prettier**: Code formatting and style consistency

## Infrastructure
- **CORS**: Cross-origin resource sharing configured for multiple environments
- **Environment Variables**: Configuration management for different deployment environments
- **Proxy Configuration**: Vite proxy setup for seamless frontend-backend communication
- **Replit Integration**: Dynamic domain handling for cloud development environment