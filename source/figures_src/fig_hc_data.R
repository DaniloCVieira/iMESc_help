# Data for images/hc-dendrogram-linkage.png: a small 2-D data set clustered as in the iMESc app
# (inst/www/funs_sominter.R, cutsom_new: factoextra::hcut on a vegan::vegdist distance).
# Usage: Rscript fig_hc_data.R <out.json>
args<-commandArgs(TRUE)
X<-rbind(c(1.0,1.2),c(1.6,1.9),c(0.7,2.1),c(1.9,1.0),c(1.3,0.5),
         c(4.6,4.3),c(5.3,4.9),c(4.9,3.6),c(5.7,4.1),
         c(5.6,1.2),c(6.2,0.7),c(6.6,1.5))
rownames(X)<-seq_len(nrow(X))
k<-3
d<-vegan::vegdist(X,"euclidean")
hc<-factoextra::hcut(d,k,hc_func="hclust",hc_method="ward.D2",isdiss=TRUE)
n<-nrow(X)
# dendrogram segments: leaves at x = position in hc$order, nodes at the mean x of their children
xpos<-numeric(n); xpos[hc$order]<-seq_len(n)
nodex<-numeric(n-1); nodeh<-hc$height
segs<-list()
childx<-function(j) if(j<0) xpos[-j] else nodex[j]
childh<-function(j) if(j<0) 0 else nodeh[j]
leaves<-function(j) if(j<0) -j else c(leaves(hc$merge[j,1]),leaves(hc$merge[j,2]))
for(i in seq_len(n-1)){
  a<-hc$merge[i,1]; b<-hc$merge[i,2]
  nodex[i]<-(childx(a)+childx(b))/2
  ga<-unique(hc$cluster[leaves(a)]); gb<-unique(hc$cluster[leaves(b)])
  segs[[i]]<-list(xa=childx(a),ha=childh(a),xb=childx(b),hb=childh(b),h=nodeh[i],
                  ga=if(length(ga)==1) ga else 0,gb=if(length(gb)==1) gb else 0)
}
hs<-sort(hc$height)
cut<-mean(hs[c(n-k,n-k+1)])
# linkage between the groups 1 and 2 (closest and farthest pair, centroids)
A<-which(hc$cluster==hc$cluster[1]); B<-which(hc$cluster==hc$cluster[6])
D<-as.matrix(d)[A,B,drop=FALSE]
cl<-which(D==min(D),arr.ind=TRUE)[1,]; fa<-which(D==max(D),arr.ind=TRUE)[1,]
out<-list(X=unname(X),cluster=unname(hc$cluster),order=hc$order,segs=segs,cut=cut,k=k,
          A=A,B=B,closest=c(A[cl[1]],B[cl[2]]),farthest=c(A[fa[1]],B[fa[2]]),
          cA=colMeans(X[A,]),cB=colMeans(X[B,]),
          dmin=min(D),dmax=max(D),dmean=mean(D))
cat("clusters:",hc$cluster,"\nheights:",round(hc$height,2),"\ncut:",cut,"\n")
writeLines(jsonlite::toJSON(out,digits=5,auto_unbox=TRUE),args[1])
