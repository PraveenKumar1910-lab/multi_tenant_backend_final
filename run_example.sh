#!/bin/bash
# Quick example to run locally (assumes MongoDB running on localhost:27017)
export MONGODB_URI="mongodb://localhost:27017"
export JWT_SECRET="change_this_secret"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
