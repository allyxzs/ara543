# ARA 543 — Eventos
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara543 demo

grafico:
	./bin/ara543 grafico assets/grafico.svg

serve:
	./bin/ara543 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara543 demo
	./bin/ara543 grafico /tmp/grafico-543.svg
	diff assets/grafico.svg /tmp/grafico-543.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
