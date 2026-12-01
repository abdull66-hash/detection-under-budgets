# Commands for the repository. This file needs "make".
# On Windows without make, run the python commands directly.

.PHONY: setup data test p1 p1-quick p2 p3 all clean

# Install the packages
setup:
	pip install -r requirements.txt

# Check that the dataset is in data/ and is not damaged
data:
	python data/download.py

# Run all unit tests
test:
	python -m pytest -v

# Project 1: run every step and save the results
p1:
	python run_all.py

# Project 1: quick check of the setup (tests, dataset check, EDA)
p1-quick:
	python run_all.py --quick

# Projects 2 and 3 are not built yet
p2:
	@echo "Project 2 is not built yet"

p3:
	@echo "Project 3 is not built yet"

# Run everything
all: p1 p2 p3

# Remove cache folders. The data is never removed.
clean:
	rm -rf .pytest_cache __pycache__