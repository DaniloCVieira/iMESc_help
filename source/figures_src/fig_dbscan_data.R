# Data for images/dbscan-concepts.png, computed with the DBSCAN/HDBSCAN functions of the iMESc app
# (inst/R/module09_dbscan.R, engine part). Usage: Rscript fig_dbscan_data.R <path to module09_dbscan.R> <out.json>
args<-commandArgs(TRUE)
src<-readLines(args[1])
end<-grep("^dbscan_module<-list", src, fixed=FALSE)[1]-1
eval(parse(text=src[seq_len(end)]))

set.seed(4)
# (a) concept: a curved group, a compact group, one border point and isolated points (designed layout)
t<-0:10
arc<-cbind(1.0+0.42*t,2.6+1.1*sin(t/3.2))
arc<-rbind(arc,cbind(arc[c(2,4,6,8,10),1]+0.12,arc[c(2,4,6,8,10),2]+0.38))
blob<-cbind(7.6+0.42*cos(seq(0,2*pi,length.out=9)[-9]),2.6+0.42*sin(seq(0,2*pi,length.out=9)[-9]))
blob<-rbind(blob,c(7.6,2.6),c(7.9,3.25),c(7.25,3.2))
brd<-c(arc[11,1]+0.55,arc[11,2]-0.05)
A<-rbind(arc,blob,brd,c(5.6,5.2),c(9.5,0.9),c(0.6,5.0),c(4.6,0.5))
prepA<-dbs_prepare(A)
epsA<-0.8; mpA<-4
mA<-dbs_dbscan(prepA,epsA,mpA)

# (b, c) groups of different densities
B<-rbind(cbind(rnorm(70,2,0.28),rnorm(70,2,0.28)),
         cbind(rnorm(45,5.5,0.9),rnorm(45,4,0.8)),
         cbind(runif(12,0,8),runif(12,0,7)))
prepB<-dbs_prepare(B)
mpB<-5
kd<-sort(dbs_core_dist(prepB,mpB))
knee<-dbs_knee(kd)
eps_small<-0.35
mB1<-dbs_dbscan(prepB,eps_small,mpB)
eps_knee<-unname(knee[[2]])
mB3<-dbs_dbscan(prepB,eps_knee,mpB)
mB2<-dbs_hdbscan(prepB,minPts=mpB,min_cluster_size=12)
out<-list(A=A,clA=mA$cluster,coreA=mA$core,epsA=epsA,mpA=mpA,
          B=B,kd=kd,knee=knee,eps_small=eps_small,clB1=mB1$cluster,clB2=mB2$cluster,clB3=mB3$cluster,eps_knee=eps_knee,mpB=mpB)
cat(sprintf("A: clusters %d, noise %d, core %d, border %d\n",max(mA$cluster),sum(mA$cluster==0),sum(mA$core),sum(!mA$core&mA$cluster>0)))
cat(sprintf("B dbscan knee eps %.2f: clusters %d noise %d
",eps_knee,max(mB3$cluster),sum(mB3$cluster==0)))
cat(sprintf("B dbscan eps %.2f: clusters %d noise %d | hdbscan clusters %d noise %d | knee %s\n",eps_small,max(mB1$cluster),sum(mB1$cluster==0),max(mB2$cluster),sum(mB2$cluster==0),paste(knee,collapse=",")))
writeLines(jsonlite::toJSON(out,digits=5,auto_unbox=TRUE),args[2])
