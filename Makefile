PYTHON ?= python3
VENV ?= .venv
DATASET ?= data/raw/web-NotreDame.txt.gz
DATASET_URL ?= https://snap.stanford.edu/data/$(notdir $(DATASET))
DATASETS ?= web-NotreDame web-Stanford web-Google web-BerkStan
ALGORITHMS ?= base impr
MEMORY ?= 10000 50000 100000
RUNS ?= 3
SEED ?= 42
OUTPUT ?= results/results.csv

.PHONY: all data test test-dataset run experiments plots report clean

all: test

data: $(DATASET)

$(DATASET):
	mkdir -p $(dir $(DATASET))
	curl -L -o $(DATASET) $(DATASET_URL)

test:
	$(PYTHON) -m unittest discover -s tests -t . -v

test-dataset: $(DATASET)
	RUN_DATASET_TESTS=1 $(PYTHON) -m unittest tests.test_dataset -v

run: $(DATASET)
	$(PYTHON) -m src.run_experiment --dataset $(DATASET) --algorithms $(ALGORITHMS) \
		--memory $(MEMORY) --runs $(RUNS) --seed $(SEED) --output $(OUTPUT)

experiments:
	mkdir -p results
	for d in $(DATASETS); do \
		$(MAKE) -s run DATASET=data/raw/$$d.txt.gz MEMORY="10000 25000 50000 100000" RUNS=10 \
			OUTPUT=results/$$d.csv | tee results/$$d.log; \
	done

$(VENV)/bin/python:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install matplotlib

plots: $(VENV)/bin/python
	$(VENV)/bin/python -m src.plot_results

report:
	cd report && pdflatex -interaction=nonstopmode report.tex && pdflatex -interaction=nonstopmode report.tex

clean:
	rm -rf results
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
