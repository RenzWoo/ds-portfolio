---
description: Data science case studies, each written up with where the data came from, how it was cleaned and stored, what the results show, and what would make it better.
title: Featured Projects
---

Data science case studies, each written up with where the data came from, how it was cleaned and stored, what the results show, and what would make it better.

<div class="bento-grid">
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-blue">Generative AI · RAG</span></div>
<h3 class="bento-card-title"><a href="projects/smart-trip-cdo.ipynb">SmartTrip CDO</a></h3>
<p class="bento-card-body">A zero-cost static RAG pipeline: an LLM parses the request, pandas retrieves places from a hand-curated Cagayan de Oro table, and the LLM writes the itinerary from those rows only. Reports where it misses its own targets.</p>
<div class="bento-stack"><i class="dot dot-py"></i>pandas · Gemini 2.5 Flash</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/smart-trip-cdo.ipynb">Case Study &rarr;</a><div class="bento-links"></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-violet">Machine Learning</span></div>
<h3 class="bento-card-title"><a href="projects/market-direction-ml.ipynb">Market Direction Prediction</a></h3>
<p class="bento-card-body">Forex bars from MetaTrader 5, engineered features, and volatility-scaled labels, with tuned Random Forest, LightGBM, and XGBoost under time-aware validation. The holdout shows little to no edge, and the page says so.</p>
<div class="bento-stack"><i class="dot dot-py"></i>scikit-learn · Optuna · LightGBM</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/market-direction-ml.ipynb">Case Study &rarr;</a><div class="bento-links"></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-blue">NLP · Generative AI</span></div>
<h3 class="bento-card-title"><a href="projects/kaggle-dataset-finder.ipynb">Kaggle Dataset Finder</a></h3>
<p class="bento-card-body">Describe the data you need in plain English. An LLM and sentence embeddings shortlist Kaggle datasets, then a second pass checks the real column names and sample values.</p>
<div class="bento-stack"><i class="dot dot-py"></i>Gemini · sentence-transformers · Kaggle API</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/kaggle-dataset-finder.ipynb">Case Study &rarr;</a><div class="bento-links"></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-green">Statistical Inference</span></div>
<h3 class="bento-card-title"><a href="projects/coffee-bootstrap.ipynb">Bootstrap Income Estimation</a></h3>
<p class="bento-card-body">Parametric, percentile, and BCa confidence intervals on skewed coffee-farmer income, with a convergence study, stress tests, a block bootstrap, and subgroup intervals.</p>
<div class="bento-stack"><i class="dot dot-r"></i>R · boot · ggplot2</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/coffee-bootstrap.ipynb">Case Study &rarr;</a><div class="bento-links"></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-green">Data Engineering</span></div>
<h3 class="bento-card-title"><a href="projects/visitor-tracker.ipynb">Visitor Geolocation Tracker</a></h3>
<p class="bento-card-body">A FastAPI service that captures, enriches, and stores visit data in SQLite through SQLAlchemy, with a protected admin area, CSV export, and a privacy and consent section.</p>
<div class="bento-stack"><i class="dot dot-py"></i>FastAPI · SQLAlchemy · SQLite</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/visitor-tracker.ipynb">Case Study &rarr;</a><div class="bento-links"><a class="bento-sublink" href="https://wifi-location-tracker.onrender.com" target="_blank" rel="noopener">Live App &nearr;</a></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-rose">Geospatial · Visualization</span></div>
<h3 class="bento-card-title"><a href="projects/diabetes-3d-map.ipynb">U.S. Diabetes 3D Choropleth</a></h3>
<p class="bento-card-body">County-level adult diabetes prevalence for the contiguous U.S. as a ray-traced 3D map. It separates how many people have diabetes from what share of people do.</p>
<div class="bento-stack"><i class="dot dot-r"></i>R · sf · rayshader</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/diabetes-3d-map.ipynb">Case Study &rarr;</a><div class="bento-links"></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-rose">EDA · Data Storytelling</span></div>
<h3 class="bento-card-title"><a href="projects/volcanic-eruptions.ipynb">Philippine Volcanic Eruptions</a></h3>
<p class="bento-card-body">Does explosivity predict deaths? An exploratory analysis and infographic, with a sensitivity check showing how much the answer moves with the selection rule.</p>
<div class="bento-stack"><i class="dot dot-r"></i>R · tidyverse · ggplot2</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/volcanic-eruptions.ipynb">Case Study &rarr;</a><div class="bento-links"></div></div>
</div>
<div class="bento-card">
<div>
<div class="bento-card-header"><span class="bento-tag tag-violet">Computer Vision · Global Health</span></div>
<h3 class="bento-card-title"><a href="projects/e-eye.ipynb">E-EYE Refractive Screening</a></h3>
<p class="bento-card-body">A Raspberry Pi with one off-axis infrared LED estimates refractive error from a 5-second eye video, fusing a 10-frame CNN with 7 optical features. Tested on 51 real eyes, nothing beat a two-parameter baseline — and the write-up says so.</p>
<div class="bento-stack"><i class="dot dot-py"></i>TensorFlow/Keras · OpenCV · Raspberry Pi</div>
</div>
<div class="bento-card-footer"><a class="bento-link" href="projects/e-eye.ipynb">Case Study &rarr;</a><div class="bento-links"><a class="bento-sublink" href="https://github.com/RenzWoo/eeye" target="_blank" rel="noopener">GitHub &nearr;</a></div></div>
</div>
</div>
