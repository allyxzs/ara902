.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara902 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara902 demo

grafico:
	./bin/ara902 grafico assets/grafico.svg

serve:
	./bin/ara902 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara902 grafico /tmp/ara902-grafico-check.svg
	diff assets/grafico.svg /tmp/ara902-grafico-check.svg
	./bin/ara902 demo > /dev/null
	./bin/ara902 simular exemplo/cenario.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
