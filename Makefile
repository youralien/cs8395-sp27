PY ?= python3

site:            ## build the website into site/public
	$(PY) site/build.py

preview: site    ## serve the site at http://localhost:8000
	$(PY) -m http.server -d site/public 8000

frames:          ## Vanderbilt title/agenda/break/etc. slides for every session (.pptx + .pdf)
	$(PY) slides/tools/session_slides.py --pdf

template:        ## one-of-each style sheet: slides/template/CS8395-template.pptx
	$(PY) slides/tools/session_slides.py --template --pdf

rebrand:         ## text-replace every .pptx in slides/source/penn -> *-vu.pptx
	$(PY) slides/tools/rebrand_pptx.py slides/source/penn/*.pptx

audit:           ## flag Penn-specific slides; create missing manifests
	$(PY) slides/tools/audit.py

decks:           ## assemble every session's 3-hour deck (review pages tagged red)
	$(PY) slides/tools/assemble.py --all --stamp

.PHONY: site preview frames template rebrand audit decks
