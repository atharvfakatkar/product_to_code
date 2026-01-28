# Installation Tips - Avoiding Numpy Compilation Issues

## Problem
Pip hangs when trying to compile numpy from source (lines 387-394 in terminal).

## Solution

### Option 1: Use Pre-built Wheels (Recommended)

Cancel the current installation (Ctrl+C) and run:

```bash
# Upgrade pip, setuptools, and wheel to latest versions
pip install --upgrade pip setuptools wheel

# Install using only pre-built wheels (no compilation)
pip install --only-binary :all: -r requirements.txt
```

### Option 2: Install System Dependencies First

If you're on Linux and still having issues:

```bash
# Install Python development headers (required for some packages)
sudo dnf install python3-devel  # Fedora/RHEL
# OR
sudo apt-get install python3-dev  # Ubuntu/Debian

# Then install requirements
pip install -r requirements.txt
```

### Option 3: Install Dependencies One by One

If bulk install fails, try installing critical packages first:

```bash
# Core dependencies first
pip install fastapi uvicorn SQLAlchemy asyncpg pydantic pydantic-settings

# Then LangChain packages
pip install langchain-core langchain-google-genai

# Then search and testing
pip install duckduckgo-search pytest pytest-asyncio
```

## What Was Removed

I've simplified `requirements.txt` to only include what's **directly imported** in your code:

- ✅ **Kept**: `langchain-google-genai` (directly imported)
- ✅ **Kept**: `langchain-core` (directly imported)
- ❌ **Removed**: `langchain` (will be installed automatically as a dependency)
- ❌ **Removed**: `langchain-community` (not used in your code)

The removed packages will be installed automatically as transitive dependencies if `langchain-google-genai` needs them, but this avoids unnecessary compilation.

## Verify Installation

After installation, verify everything works:

```bash
python -c "from langchain_google_genai import ChatGoogleGenerativeAI; print('✅ LangChain Gemini OK')"
python -c "from duckduckgo_search import DDGS; print('✅ DuckDuckGo OK')"
```

