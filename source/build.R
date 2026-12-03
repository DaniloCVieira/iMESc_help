# Builds the iMESc_help site: renders index.Rmd (here, in source/) and copies the site to ../docs,
# the folder published by GitHub Pages (https://danilocvieira.github.io/iMESc_help).
# Run from the repository root (Rscript source/build.R) or from source/.
# Needs rmarkdown and rmdformats (only for the help; they are not iMESc dependencies).
# The app loads the tutorial videos from docs/images/*.mp4: do not rename or move them.

if (basename(getwd()) != "source" && dir.exists("source")) setwd("source")

# pandoc shipped with RStudio, when it is not on the PATH
if (!nzchar(Sys.which("pandoc")) && !nzchar(Sys.getenv("RSTUDIO_PANDOC"))) {
  Sys.setenv(RSTUDIO_PANDOC = "C:/Program Files/RStudio/resources/app/bin/quarto/bin/tools")
}

rmarkdown::render("index.Rmd", quiet = TRUE)

# The help is one long page: images load only when scrolled to (except the cover figure), and
# videos fetch only their first frame and duration until played.
h <- readLines("index.html", warn = FALSE, encoding = "UTF-8")
h <- gsub("<img( |$)(?![^>]*(loading=|id=\"intro_fig\"))", "<img loading=\"lazy\"\\1", h, perl = TRUE)
h <- gsub("<video( |$)(?![^>]*preload=)", "<video preload=\"metadata\"\\1", h, perl = TRUE)
writeLines(h, "index.html", useBytes = TRUE)

out <- "../docs"
dir.create(out, showWarnings = FALSE)
for (f in c("index.html", "styles.css")) {
  file.copy(f, file.path(out, f), overwrite = TRUE)
}
for (d in c("site_libs", "images", "gif", "biblio")) {
  file.copy(d, out, recursive = TRUE, overwrite = TRUE)
}
cat("Site built in", normalizePath(out), "\n")
