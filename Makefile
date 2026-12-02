SHELL := /bin/bash
-include .env
export

PORT ?= 8000

.PHONY: help install run request load stop

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

install: ## Install Python dependencies
	uv sync

run: ## Run the app on port $(PORT)
	uv run python -m uvicorn server:app --host 0.0.0.0 --port $(PORT)

request: ## POST one topic to /haiku
	curl -s -X POST http://localhost:$(PORT)/haiku \
	  -H 'Content-Type: application/json' \
	  -d '{"topic":"autumn leaves"}' | python3 -m json.tool

load: ## Send 10 requests so dashboards have data
	@for t in "autumn leaves" "morning coffee" "city rain" "mountain snow" "ocean tide" \
	          "night train" "spring garden" "desert wind" "old library" "first frost"; do \
	  curl -s -X POST http://localhost:$(PORT)/haiku -H 'Content-Type: application/json' \
	    -d "{\"topic\":\"$$t\"}" > /dev/null && echo "sent: $$t"; \
	done
