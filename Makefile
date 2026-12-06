run:
	python -m pip install --no-deps -e . && python -m yubi_portfolio.cli --days 504 --accounts 50 --seed 42

test:
	python -m pip install --no-deps -e . && python -m pytest -q

benchmark:
	python -m pip install --no-deps -e . && python -m yubi_portfolio.cli --days 504 --accounts 50 --seed 42 --benchmark
