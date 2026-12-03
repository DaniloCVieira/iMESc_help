# iMESc<sup>help!</sup>

The user manual of **iMESc**, an interactive machine learning app for environmental sciences.

**Read it here: <https://danilocvieira.github.io/iMESc_help/>**

The app itself is at <https://github.com/DaniloCVieira/iMESc>. Inside iMESc, the help icon at the bottom of the page and the **?** icons next to the controls open this manual and shorter explanations of each tool.

## What the manual covers

| Chapter | Content |
|----|----|
| Setup | Installation on Windows, macOS and Linux (GitHub, local copy or Docker), the first launch and troubleshooting. |
| Layout and Widgets | How the dashboard is organized and the conventions of the interface. |
| Datalist | The data structure of iMESc: the Numeric-, Factor-, Coords- and Temporal-Attributes, shapes and saved models, with an example of the input files. |
| What can I do with iMESc? | From common questions to the tools that answer them. |
| Essentials of Building a Workflow | The generic steps of an analysis, from the data to saving and sharing the results. |
| Pre-processing Tools | Creating Datalists, the Options tools, filters, transformations, imputation, partition, aggregation, palettes, savepoints and classic statistics. |
| Sidebar menu | Data Bank, Descriptive, Biodiversity and Spatial tools, Unsupervised and Supervised algorithms (training, validation, reading model performance, results and prediction) and Compare Models. |
| Appendices | Main analyses with their R packages and references, packages and functions, and the tuning parameters of each supervised model. |

Throughout the manual, "Which method?" tables help to choose among the options, "How to read" boxes explain the results, and video tutorials show the tools in use.

## Video tutorials

Short screen recordings, without narration, with captions:

| Video | Topic |
|----|----|
| [Pre-processing tools](docs/images/pre-processing.mp4) | Creating a Datalist and the main pre-processing tools |
| [Exchange Attributes](docs/images/options-exchange-factors-variables.mp4) | Copying and moving columns between attributes |
| [SHP toolbox](docs/images/options-shp-toolbox.mp4) | Creating map layers from shapefiles |
| [Descriptive tools](docs/images/module02-descriptive-tools.mp4) | Summaries, plots and ordinations |
| [Biodiversity tools](docs/images/module03-biodiversity-tools.mp4) | Diversity indices and related analyses |
| [Spatial tools](docs/images/module04-spatial-tools.mp4) | Maps and spatial analyses |
| [Self-Organizing Maps](docs/images/module05-supersom.mp4) | Training and reading a SOM |
| [Hierarchical Clustering](docs/images/module06-hierarchical-clustering.mp4) | Dendrograms and the number of clusters |
| [K-Means](docs/images/module07-kmeans.mp4) | K-means clustering |
| [Supervised Algorithms](docs/images/module08-supervised-algorithms.mp4) | Training, validating and using a model |
| [Compare Models](docs/images/module09-compare-models.mp4) | Comparing trained models |

## Repository structure

```
source/            R Markdown source of the manual
  index.Rmd        the whole manual (one page)
  build.R          renders the site and copies it to docs/
  styles.css       styles of the site
  images/, gif/    figures, animations and videos
  figures_src/     scripts that draw the schematic figures
docs/              the built site, published by GitHub Pages
```

The app loads the tutorial videos from `docs/images/*.mp4`, so these files must keep their names and location.

## Building the site

Requires R with the `rmarkdown` and `rmdformats` packages, and pandoc (shipped with RStudio). From the repository root:

``` r
source("source/build.R")
```

or `Rscript source/build.R` in a terminal. The site is written to `docs/`; open `docs/index.html` to check it before publishing.

## Errors and suggestions

If something in the manual is wrong, unclear or missing, write to [imescapp@gmail.com](mailto:imescapp@gmail.com) or open an issue in this repository, with the section and what you expected to find.

## How to cite

If you use iMESc in your work, please cite:

Vieira, D. C., Paula, F. S., Yaginuma, L. E., & Fonseca, G. (2025). iMESc – an interactive machine learning app for environmental sciences. *Frontiers in Environmental Science*, *13*, 1533292. <https://doi.org/10.3389/fenvs.2025.1533292>

## License

The manual (text, figures, animations and videos) is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): you may share and adapt it, including translations, for any purpose, giving appropriate credit. Copyright © 2023–2026 Danilo Candido Vieira and Gustavo Fonseca; see [LICENSE](LICENSE) for the full license text and [NOTICE](NOTICE).

The background music of the tutorial videos, "Minimal Ambient Technology" by penguinmusic, is from [Pixabay](https://pixabay.com/music/corporate-minimal-ambient-technology-452083/) and is used under the [Pixabay Content License](https://pixabay.com/service/license-summary/); it is not covered by CC BY 4.0. The iMESc application has [its own license](https://github.com/DaniloCVieira/iMESc).

