# Data for images/kmeans-iterations-k.png: k-means iterations and the choice of k computed as in the
# iMESc app (inst/R/module07_kmeans.R: stats::kmeans and factoextra::fviz_nbclust).
# Usage: Rscript fig_kmeans_data.R <out.json>
args<-commandArgs(TRUE)
set.seed(7)
X<-rbind(cbind(rnorm(22,1.5,0.45),rnorm(22,1.6,0.45)),
         cbind(rnorm(20,3.6,0.5),rnorm(20,5.0,0.5)),
         cbind(rnorm(18,5.6,0.45),rnorm(18,1.4,0.4)))
# starting centres: three observations, two of them in the same group (a poor start)
init_id<-c(3,10,30)
init<-X[init_id,]
nearest<-function(C) apply(X,1,function(x) which.min(colSums((t(C)-x)^2)))
steps<-list(list(centers=init,cluster=nearest(init)))
for(i in 1:10){
  m<-suppressWarnings(stats::kmeans(X,init,iter.max=i,algorithm="Lloyd"))
  steps[[i+1]]<-list(centers=unname(m$centers),cluster=unname(m$cluster),iter=m$iter)
  if(m$iter<i) break
}
conv<-length(steps)-1
wss<-factoextra::fviz_nbclust(X,kmeans,method="wss",k.max=8,nstart=10)$data
set.seed(7)
sil<-factoextra::fviz_nbclust(X,kmeans,method="silhouette",k.max=8,nstart=10)$data
out<-list(X=unname(X),init_id=init_id,steps=steps,conv=conv,
          wss=as.numeric(wss$y),sil=as.numeric(sil$y),k=as.numeric(as.character(wss$clusters)),
          sil_k=as.numeric(as.character(sil$clusters)))
cat("steps:",length(steps),"\nwss:",round(wss$y,1),"\nsil:",round(sil$y,3),"\n")
writeLines(jsonlite::toJSON(out,digits=5,auto_unbox=TRUE),args[1])
