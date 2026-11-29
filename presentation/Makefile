.PHONY: all notes figures clean
# beamer needs 2 passes (outline, frame numbers, notes); a third settles the navigation
PDFLATEX = pdflatex -interaction=nonstopmode

all: main.pdf
main.pdf: main.tex $(wildcard figures/*.pdf)
	$(PDFLATEX) main.tex && $(PDFLATEX) main.tex && $(PDFLATEX) main.tex

notes: main.tex $(wildcard figures/*.pdf)
	for i in 1 2 3; do $(PDFLATEX) -jobname=main-notes '\def\withnotes{1}\input{main.tex}' || exit 1; done

figures:  # regenerate slide figures from ../results (needs the dev_venv)
	cd .. && dev_venv/bin/python presentation/scripts/make_figures.py

clean:
	rm -f *.aux *.log *.nav *.out *.snm *.toc *.vrb *.fls main.pdf main-notes.pdf
