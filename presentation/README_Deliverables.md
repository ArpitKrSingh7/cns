# Team CNS10 research seminar

- `CNS10_BPSO_AHDL_IDS_Presentation.pptx`: exactly 14 widescreen slides; editable text, shapes, and three native tables; original-paper architecture details; slide numbers, source footers, and speaker notes.
- `CNS10_BPSO_AHDL_IDS_Slides.pdf`: matching slide handout generated from the shared layout.
- `CNS10_BPSO_AHDL_IDS_Explanation.pdf`: 18-page simple-language study guide compiled from LaTeX, including workflow, vocabulary, encoding, BPSO, datasets, metrics, results, limitations, speaking prompts, questions, and references.
- `CNS10_BPSO_AHDL_IDS_Explanation.tex` and `assets/`: editable LaTeX source and extracted paper figures.

The attached paper is the sole technical source. Scores were visually cross-checked against its original tables. SWaT accuracy comes from Table IX. The paper does not state split percentages or multiclass averaging. Table II reports eight Gas Pipeline classes, while its reported confusion matrix uses binary normal/attack detection. The guide makes those reporting limits explicit.

To rebuild the guide, keep `assets/` next to the `.tex` file and run Tectonic from this directory:

```sh
tectonic --keep-logs CNS10_BPSO_AHDL_IDS_Explanation.tex
```

`build_presentation.py` creates the editable PowerPoint and matching slide handout using Python 3, Pillow, and ReportLab. It does not need network access. `verify_deliverables.py` checks the OOXML package, all relationships, slide count, table values, notes, PDF page counts, and LaTeX compilation log. It additionally needs lxml and the Poppler utilities `pdfinfo` and `pdftotext`.

Original-paper images are attributed to Lu et al., IEEE, 2025. References other than the main paper were transcribed from its bibliography and were not independently consulted. The original attached PDF is not included in the source archive.
