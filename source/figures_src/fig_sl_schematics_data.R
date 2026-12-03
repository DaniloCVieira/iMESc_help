# Data for the algorithm schematics of the Supervised Algorithms help (inst/www/sl-schematics/<model>.png),
# drawn by fig_sl_schematics.py. Fits the real R functions behind the caret methods on small toy data:
# rpart (tree + cp table), kernlab::ksvm (linear and radial SVM, eps-SVR), nnet (decay), caret::avNNet
# (repeats from different seeds) and monmlp (ensemble, monotone constraint).
# Usage: Rscript fig_sl_schematics_data.R <out.json>
args<-commandArgs(TRUE)
out<-list()

# ---- toy data (the same generators as fig_sl_algorithms.R)
moons<-function(n,noise){
  t1<-stats::runif(n/2,0,pi); t2<-stats::runif(n/2,0,pi)
  x<-rbind(cbind(cos(t1),sin(t1)),cbind(1-cos(t2),0.5-sin(t2)))
  x<-x+matrix(stats::rnorm(2*n,0,noise),n,2)
  data.frame(x1=x[,1],x2=x[,2],y=factor(rep(c("A","B"),each=n/2)))
}
truth<-function(x) sin(1.2*x)+0.15*x

# ---- rpart: tree, cp table and the pruned tree
set.seed(9)
cls<-moons(120,0.3)
set.seed(1)
full<-rpart::rpart(y~x1+x2,data=cls,method="class",control=rpart::rpart.control(cp=0,minsplit=4,minbucket=2,xval=10))
cpt<-full$cptable
i_min<-which.min(cpt[,"xerror"])
# 1-SE rule: the smallest tree within one SE of the minimum cross-validated error
i_1se<-min(which(cpt[,"xerror"]<=cpt[i_min,"xerror"]+cpt[i_min,"xstd"]))
cp_use<-cpt[i_1se,"CP"]
pr<-rpart::prune(full,cp=cp_use*1.0001)
tree_nodes<-function(f,lev){
  fr<-f$frame; ids<-as.integer(rownames(fr)); isleaf<-fr$var=="<leaf>"
  nsp<-fr$ncompete+fr$nsurrogate+(!isleaf)
  start<-cumsum(c(1,nsp))[seq_along(ids)]
  lapply(seq_along(ids),function(k){
    nd<-list(id=ids[k],leaf=isleaf[k],n=fr$n[k],cls=lev[fr$yval[k]],counts=unname(fr$yval2[k,2:3]))
    if(!isleaf[k]){
      s<-f$splits[start[k],]
      nd$var<-as.character(fr$var[k]); nd$cut<-unname(s["index"]); nd$left_lt<-unname(s["ncat"])<0
    }
    nd})
}
out$rpart<-list(X=unname(as.matrix(cls[,1:2])),y=as.character(cls$y),nodes=tree_nodes(pr,levels(cls$y)),
                cptable=unname(cpt[,c("CP","nsplit","rel error","xerror","xstd")]),i_use=i_1se,cp_use=cp_use)
cat("rpart: splits",cpt[,"nsplit"],"\n xerror",round(cpt[,"xerror"],3),"\n use",i_1se,"cp",cp_use,"\n")

# ---- linear SVM (kernlab vanilladot): f(x) = w.x - b
lin_fit<-function(X,y,C){
  m<-kernlab::ksvm(X,y,type="C-svc",kernel="vanilladot",C=C,scaled=FALSE)
  sv<-kernlab::alphaindex(m)[[1]]; co<-kernlab::coef(m)[[1]]
  list(w=unname(colSums(co*X[sv,,drop=FALSE])),b=kernlab::b(m),sv=sv,alpha=abs(co),C=C)
}
blobs<-function(n,sd,d){
  X<-rbind(cbind(stats::rnorm(n,-d,sd),stats::rnorm(n,-d*0.6,sd)),cbind(stats::rnorm(n,d,sd),stats::rnorm(n,d*0.6,sd)))
  list(X=X,y=factor(rep(c("A","B"),each=n)))
}
set.seed(11); sep<-blobs(18,0.42,1.05)
set.seed(5); ovl<-blobs(22,0.62,0.8)
out$svmlin<-list(sep=list(X=unname(sep$X),y=as.character(sep$y),fit=lin_fit(sep$X,sep$y,1000)),
                 ovl=list(X=unname(ovl$X),y=as.character(ovl$y),small=lin_fit(ovl$X,ovl$y,0.05),large=lin_fit(ovl$X,ovl$y,100)))
cat("svm sep: n SV",length(out$svmlin$sep$fit$sv)," small C SV",length(out$svmlin$ovl$small$sv)," large C SV",length(out$svmlin$ovl$large$sv),"\n")
# eps-SVR with a linear kernel
set.seed(4)
xr<-sort(stats::runif(26,0,10)); yr<-0.6+0.25*xr+stats::rnorm(26,0,0.4)
m<-kernlab::ksvm(matrix(xr),yr,type="eps-svr",kernel="vanilladot",epsilon=0.3,C=1,scaled=FALSE)
sv<-kernlab::alphaindex(m); co<-kernlab::coef(m)
out$svr<-list(x=xr,y=yr,w=sum(co*xr[sv]),b=kernlab::b(m),eps=0.3,sv=sv)

# ---- radial SVM on ring data: decision values on a grid
set.seed(3)
nA<-45; nB<-55
rA<-abs(stats::rnorm(nA,0,0.55)); aA<-stats::runif(nA,0,2*pi)
rB<-stats::rnorm(nB,1.75,0.3); aB<-stats::runif(nB,0,2*pi)
XR<-rbind(cbind(rA*cos(aA),rA*sin(aA)),cbind(rB*cos(aB),rB*sin(aB)))
yR<-factor(rep(c("A","B"),c(nA,nB)))
gx<-seq(-2.6,2.6,length.out=105); gy<-seq(-2.4,2.4,length.out=97)
G<-as.matrix(expand.grid(gx,gy))
rad_fit<-function(sigma,C){
  m<-kernlab::ksvm(XR,yR,type="C-svc",kernel="rbfdot",kpar=list(sigma=sigma),C=C,scaled=FALSE)
  d<-kernlab::predict(m,G,type="decision")
  list(sigma=sigma,C=C,sv=kernlab::alphaindex(m)[[1]],z=unname(round(as.numeric(d),4)),
       err=mean(kernlab::predict(m,XR)!=yR))
}
sig_auto<-mean(kernlab::sigest(XR,scaled=FALSE)[c(1,3)])
out$svmrad<-list(X=unname(XR),y=as.character(yR),gx=gx,gy=gy,
                 s_small=rad_fit(0.5,1),s_large=rad_fit(25,1),
                 sig_auto=sig_auto,c_small=rad_fit(sig_auto,0.25),c_large=rad_fit(sig_auto,256))
cat("rad: sig_auto",sig_auto,"SV",length(out$svmrad$s_small$sv),length(out$svmrad$s_large$sv),
    length(out$svmrad$c_small$sv),length(out$svmrad$c_large$sv),"\n err",out$svmrad$s_small$err,out$svmrad$s_large$err,
    out$svmrad$c_small$err,out$svmrad$c_large$err,"\n")

# ---- neural networks on the 1-D regression toy (standardised x, as caret does)
set.seed(7)
reg<-data.frame(x=sort(stats::runif(150,0,10)))
reg$y<-truth(reg$x)+stats::rnorm(nrow(reg),0,0.3)
set.seed(21)
sub<-reg[sort(sample(nrow(reg),40)),]
mu<-mean(reg$x); s<-stats::sd(reg$x)
xg<-seq(0,10,length.out=200)
zg<-data.frame(x=(xg-mu)/s)
nn_curve<-function(d,decay,size,seed){
  set.seed(seed)
  m<-nnet::nnet(y~x,data=data.frame(x=(d$x-mu)/s,y=d$y),size=size,decay=decay,linout=TRUE,maxit=3000,trace=FALSE)
  as.numeric(predict(m,zg))
}
out$nnet<-list(x=sub$x,y=sub$y,xg=xg,truth=truth(xg),
               d0=nn_curve(sub,0,12,3),decays=c(0.001,0.01,0.05,0.1),
               dd=t(sapply(c(0.001,0.01,0.05,0.1),function(dc) nn_curve(sub,dc,12,3))))
# avNNet: 5 repeats from different seeds (bag = FALSE), size 3
set.seed(9)
av<-caret::avNNet(data.frame(x=(reg$x-mu)/s),reg$y,size=3,decay=0.01,repeats=5,linout=TRUE,trace=FALSE,maxit=60)
av_m<-sapply(av$model,function(m) as.numeric(predict(m,zg)))
out$avnnet<-list(x=reg$x,y=reg$y,xg=xg,truth=truth(xg),members=unname(t(av_m)),mean=rowMeans(av_m),seeds=av$seeds)
# monmlp: ensemble of 5 networks from random starts (few iterations, so that the members differ visibly)
ITER<-60
set.seed(5)
mx<-matrix((reg$x-mu)/s); my<-matrix(reg$y)
mm<-monmlp::monmlp.fit(mx,my,hidden1=4,n.ensemble=5,silent=TRUE,iter.max=ITER)
pm<-monmlp::monmlp.predict(matrix(zg$x),mm)
mens<-sapply(attr(pm,"ensemble"),as.numeric)
# monotone constraint, on data that increase with a wiggle
set.seed(8)
xm<-sort(stats::runif(90,0,10)); ym<-0.25*xm+0.5*sin(1.4*xm)+stats::rnorm(90,0,0.2)
zm<-matrix((xm-mean(xm))/stats::sd(xm)); zgm<-matrix((xg-mean(xm))/stats::sd(xm))
set.seed(5)
mfree<-monmlp::monmlp.fit(zm,matrix(ym),hidden1=4,n.ensemble=5,silent=TRUE,iter.max=1000)
set.seed(5)
mmon<-monmlp::monmlp.fit(zm,matrix(ym),hidden1=4,n.ensemble=5,monotone=1,silent=TRUE,iter.max=1000)
out$monmlp<-list(x=reg$x,y=reg$y,xg=xg,members=unname(t(mens)),mean=as.numeric(pm),iter=ITER,
                 xm=xm,ym=ym,free=as.numeric(monmlp::monmlp.predict(zgm,mfree)),
                 mono=as.numeric(monmlp::monmlp.predict(zgm,mmon)))

writeLines(jsonlite::toJSON(out,digits=5,auto_unbox=TRUE),args[1])
cat("written",args[1],"\n")
