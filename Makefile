.DEFAULT_GOAL := help
PYTHON ?= python3
BUILD  := build

# Any Chromium will do. Override with CHROME=/path/to/binary.
# Resolved in the shell, not with $(wildcard): the macOS path contains a space, and
# make's word-splitting would truncate it at "/Applications/Google".
CHROME ?= $(shell for p in \
		"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
		"/Applications/Chromium.app/Contents/MacOS/Chromium" \
		"$$(command -v google-chrome)" "$$(command -v chromium)"; do \
		[ -n "$$p" ] && [ -x "$$p" ] && printf '%s' "$$p" && break; done)

DOCS := workbook runbook
PDFS := $(addprefix $(BUILD)/,$(addsuffix .pdf,$(DOCS)))

.PHONY: help check facts prose sources build draft pdf release clean

help: ## Show this help
	@grep -hE '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-7s\033[0m %s\n", $$1, $$2}'

check: facts prose ## Run every gate the build enforces
	@$(PYTHON) tools/render_sources.py --check

facts: ## Verify every fact has a primary source, a quote, and a read date
	@$(PYTHON) tools/validate_facts.py

prose: ## Verify prose states no number it has not cited
	@$(PYTHON) tools/lint_prose.py

verify: ## Re-check stored quotes against live sources (networked; KEY=<key> for one)
	@$(PYTHON) tools/verify_source.py $(KEY)

sources: ## Regenerate docs/SOURCES.md from the facts layer
	@$(PYTHON) tools/render_sources.py

release: ## Cut a dated GitHub release with fresh PDFs (DRY=1 to preview)
	@bash tools/release.sh $(if $(DRY),--dry-run,)

build: check ## Render the Workbook and Runbook to print-ready PDFs
	@$(PYTHON) tools/render.py
	@$(MAKE) --no-print-directory pdf

draft: ## Render with unverified values, watermarked. Never distribute the output.
	@$(PYTHON) tools/render.py --draft
	@$(MAKE) --no-print-directory pdf

pdf: $(PDFS) ## Print already-rendered HTML to PDF via headless Chrome

$(BUILD)/%.pdf: $(BUILD)/%.html
	@test -n "$(CHROME)" || { echo "no Chrome found; set CHROME=/path/to/binary"; exit 1; }
	@"$(CHROME)" --headless --disable-gpu --no-pdf-header-footer \
		--print-to-pdf="$(abspath $@)" "file://$(abspath $<)" 2>/dev/null
	@echo "  $@"

clean: ## Remove build output
	@rm -rf $(BUILD)
