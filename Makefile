PYTHON ?= python
SOURCES = app.py src Spike

.PHONY: format lint typecheck test check

format:
	$(PYTHON) -m isort $(SOURCES)
	$(PYTHON) -m black $(SOURCES)

lint:
	$(PYTHON) -m pylint $(SOURCES)

typecheck:
	@echo "Type Hints und Pyright sind aus Issue 118 ausgeklammert."

test:
	@echo "Die Unit-Tests werden im separaten Testbranch gepflegt."

check:
	$(PYTHON) -m isort --check-only $(SOURCES)
	$(PYTHON) -m black --check $(SOURCES)
	$(MAKE) lint
