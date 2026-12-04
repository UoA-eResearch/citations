FROM bioconductor/bioconductor_docker:RELEASE_3_22
RUN R -q -e 'options(repos = c(CRAN = "https://cloud.r-project.org")); install.packages(c("did", "jsonlite"), Ncpus = 8); library(did); cat("did", as.character(packageVersion("did")), "\n")'
