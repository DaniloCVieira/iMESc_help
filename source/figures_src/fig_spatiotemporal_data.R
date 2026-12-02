# Data for images/spatiotemporal-neighbours.png. The neighbour rule is the function neighbor_index of the
# Spatio-temporal Features tool (inst/R/module00_preprocess.R, tool2_tab11$server), evaluated from the app source;
# the candidates of each step follow apply_spatial_summary (Same time) and apply_st_lag (Observed time levels).
# Usage: Rscript fig_spatiotemporal_data.R <path to module00_preprocess.R> <out.json>
args<-commandArgs(TRUE)
src<-readLines(args[1])
i0<-grep("^\\s*neighbor_index<-function",src)[1]
i1<-grep("^\\s*summarize_neighbors<-function",src)[1]-1
eval(parse(text=src[i0:i1]))

set.seed(11)
# 12 sampling sites, each sampled at two dates (time levels 1 = t-1 and 2 = t); rows: all sites at t-1, then at t
n<-12
xy<-NULL
while(is.null(xy)||nrow(xy)<n){
  p<-c(runif(1,0.6,9.4),runif(1,0.6,6.4))
  if(is.null(xy)||min(sqrt((xy[,1]-p[1])^2+(xy[,2]-p[2])^2))>1.35) xy<-rbind(xy,p)
}
rownames(xy)<-NULL
focal_site<-which.min((xy[,1]-5)^2+(xy[,2]-3.5)^2)
coords<-rbind(xy,xy)
tt<-rep(1:2,each=n)
site<-rep(seq_len(n),2)
dmat<-as.matrix(stats::dist(coords,upper=TRUE,diag=TRUE))
i<-n+focal_site                              # the focal observation: focal site at time t
k<-4
a<-neighbor_index(i,dmat,"knn",k,1,NULL)                                     # Spatial context, Same time unchecked
b<-neighbor_index(i,dmat,"knn",k,1,which(tt==tt[i]))                        # Spatial context, Same time checked
lev<-sort(unique(tt))
c_<-neighbor_index(i,dmat,"knn",k,1,which(tt==lev[match(tt[i],lev)-1]),other_sites=FALSE)  # Space-time lag, lag 1
pairs<-function(idx) lapply(idx,function(j) c(site=site[j],time=tt[j]))
out<-list(xy=xy,focal=focal_site,k=k,a=pairs(a),b=pairs(b),c=pairs(c_))
cat("a:",paste(site[a],tt[a],sep="@"),"\nb:",paste(site[b],tt[b],sep="@"),"\nc:",paste(site[c_],tt[c_],sep="@"),"\n")
writeLines(jsonlite::toJSON(out,digits=5,auto_unbox=TRUE),args[2])
