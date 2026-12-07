#!/bin/bash

# Overwrite files.md with the contents of files_template.md.
cat templates/analysis_tools_template.md > docs/analysis_tools.md
cat templates/arabic_tools_template.md   > docs/arabic_tools.md
cat templates/quran_tools_template.md    > docs/quran_tools.md
cat docs/index.md                        > ../README.md # For the repository README
cat docs/index.md                        > ../../README.md # For the PyPI README
cat docs/CONTRIBUTING.md                 > ../CONTRIBUTING.md


# Generate docs
./auto_gen_docs.py
