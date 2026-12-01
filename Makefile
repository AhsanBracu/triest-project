PYTHON ?= python3
DATASETS ?= web-NotreDame web-BerkStan
DATASET ?= web-NotreDame
ALGORITHMS ?= base impr
SIZES ?= 50000 100000
SEEDS ?= 1 2 50

.PHONY: all data test test-dataset evaluate trace experiments report clean

all: test

data/raw/%.txt.gz:
	mkdir -p data/raw
	curl -fL --retry 3 -o $@ https://snap.stanford.edu/data/$*.txt.gz

data: $(DATASETS:%=data/raw/%.txt.gz)

test:
	$(PYTHON) -m unittest discover -s tests -t . -v

test-dataset: data/raw/web-NotreDame.txt.gz
	RUN_DATASET_TESTS=1 $(PYTHON) -m unittest tests.test_dataset -v

evaluate: data/raw/$(DATASET).txt.gz
	$(PYTHON) -m src.evaluate_dataset $(DATASET) --algorithms $(ALGORITHMS) \
		--sizes $(SIZES) --seeds $(SEEDS)

trace: data/raw/$(DATASET).txt.gz
	$(PYTHON) -m src.trace_estimate $(DATASET)

experiments: data
	for d in $(DATASETS); do $(MAKE) -s evaluate trace DATASET=$$d || exit 1; done

report:
	cd report && pdflatex -interaction=nonstopmode report.tex && pdflatex -interaction=nonstopmode report.tex

clean:
	rm -rf data/prepared
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
