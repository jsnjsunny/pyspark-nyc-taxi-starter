PYTHON ?= python3
export PYTHONPATH := src:$(PYTHONPATH)
export SPARK_LOCAL_IP ?= 127.0.0.1

.PHONY: setup smoke test download notebooks

setup:
	$(PYTHON) -m pip install -r requirements-dev.txt

smoke:
	$(PYTHON) scripts/smoke_check.py

test:
	$(PYTHON) -m pytest

download:
	$(PYTHON) scripts/download_data.py

notebooks:
	$(PYTHON) scripts/run_notebooks.py
