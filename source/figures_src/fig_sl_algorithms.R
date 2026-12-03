# Figures of the algorithm help in the Supervised Algorithms module (inst/www/sl-algorithms/<model>.png) and
# of the module overview (inst/www/sl-overview.png).
# Usage: Rscript fig_sl_algorithms.R <output dir> [model ...]
# Every algorithm is trained with caret::train on the same toy data (5-fold CV, tuneLength = 3, predictors
# centred and scaled), so the figures can be compared: left, the decision regions of a two-class problem with
# two predictors (two interleaved half-moons); right, the fit of a one-predictor regression.
args<-commandArgs(TRUE)
out<-if(length(args)) args[1] else "."
only<-if(length(args)>1) args[-1] else NULL
dir.create(file.path(out,"sl-algorithms"),showWarnings=FALSE,recursive=TRUE)

INK<-"#1f2a33"; MUTED<-"#5f6b75"; BORDER<-"#d5dde3"
COL_A<-"#05668D"; COL_B<-"#E07A1F"
REG_A<-"#cfe3ec"; REG_B<-"#f8e0c8"

# ---- toy data
set.seed(7)
moons<-function(n,noise){
  t1<-stats::runif(n/2,0,pi); t2<-stats::runif(n/2,0,pi)
  x<-rbind(cbind(cos(t1),sin(t1)),cbind(1-cos(t2),0.5-sin(t2)))
  x<-x+matrix(stats::rnorm(2*n,0,noise),n,2)
  data.frame(x1=x[,1],x2=x[,2],y=factor(rep(c("A","B"),each=n/2)))
}
cls<-moons(200,0.22)
reg<-data.frame(x=sort(stats::runif(150,0,10)))
truth<-function(x) sin(1.2*x)+0.15*x
reg$y<-truth(reg$x)+stats::rnorm(nrow(reg),0,0.3)

gx<-seq(-1.6,2.6,length.out=150); gy<-seq(-1.1,1.6,length.out=110)
grid<-expand.grid(x1=gx,x2=gy)
xr<-data.frame(x=seq(0,10,length.out=300))

ctrl<-caret::trainControl(method="cv",number=5)
fit<-function(x,y,method){
  set.seed(1)
  extra<-switch(method,
                rf=list(ntree=300),
                gbm=list(verbose=FALSE),
                nnet=,pcaNNet=,avNNet=list(trace=FALSE,maxit=500),
                glm=if(is.factor(y)) list(family="binomial") else list(),
                gaussprRadial=,svmLinear=,svmRadial=,svmRadialCost=list(),
                monmlp=list(silent=TRUE),
                list())
  do.call(caret::train,c(list(x=x,y=y,method=method,trControl=ctrl,tuneLength=3,
                              preProcess=c("center","scale")),extra))
}
tune_label<-function(m){
  bt<-m$bestTune
  if(is.null(bt)||!ncol(bt)||identical(names(bt),"parameter")) return("no tuning parameters")
  paste(paste0(names(bt)," = ",vapply(bt,function(v) format(v,digits=3),"")),collapse=", ")
}
tuned_text<-function(tuned){
  if(!nzchar(tuned)) return(invisible())
  l<-strwrap(paste("tuned:",tuned),width=68)
  for(k in seq_along(l)) mtext(l[k],1,1.2+0.85*(k-1),cex=0.72,col=MUTED,adj=0)
}
panel_title<-function(title,sub){
  mtext(title,3,1.5,adj=0,font=2,cex=1.02,col=INK)
  mtext(sub,3,0.4,adj=0,cex=0.78,col=MUTED)
}

draw_algorithm<-function(method,file){
  mc<-try(fit(cls[,1:2],cls$y,method),silent=TRUE)
  mr<-if(method=="nb") NULL else try(fit(reg[,"x",drop=FALSE],reg$y,method),silent=TRUE)
  # predictions on the grid; a model that fits but cannot predict is treated as not fitted
  if(!inherits(mc,"try-error")){
    # in blocks of 100 rows: kernlab::gausspr fails to predict classes for more rows than the training set
    blocks<-split(seq_len(nrow(grid)),ceiling(seq_len(nrow(grid))/100))
    pc<-try(unlist(lapply(blocks,function(i) as.character(predict(mc,grid[i,,drop=FALSE])))),silent=TRUE)
    if(inherits(pc,"try-error")) {cat("  classification predict failed:",pc); mc<-pc}
  } else cat("  classification fit failed:",mc)
  if(!is.null(mr)&&!inherits(mr,"try-error")){
    pr<-try(predict(mr,xr),silent=TRUE)
    if(inherits(pr,"try-error")) {cat("  regression predict failed:",pr); mr<-pr}
  } else if(!is.null(mr)) cat("  regression fit failed:",mr)
  ragg::agg_png(file,width=1000,height=430,res=110,background="white")
  layout(matrix(1:2,1)); par(oma=c(0,0,0,0))
  # classification
  par(mar=c(3.2,2.4,3.2,1))
  plot(NA,xlim=range(gx),ylim=range(gy),axes=FALSE,xlab="",ylab="",asp=1)
  if(!inherits(mc,"try-error")){
    z<-matrix(as.numeric(pc=="B"),length(gx),length(gy))
    image(gx,gy,z,col=c(REG_A,REG_B),add=TRUE,useRaster=TRUE)
    contour(gx,gy,z,levels=0.5,drawlabels=FALSE,add=TRUE,col=INK,lwd=1.4)
    acc<-mean(predict(mc,cls[,1:2])==cls$y)
    sub<-sprintf("training accuracy %.0f%%",100*acc); tuned<-tune_label(mc)
  }else {sub<-"could not be fitted to the toy data"; tuned<-""}
  points(cls$x1,cls$x2,pch=21,bg=ifelse(cls$y=="A",COL_A,COL_B),col="white",cex=0.95,lwd=0.6)
  rect(min(gx),min(gy),max(gx),max(gy),border=BORDER)
  mtext("x1",1,0.2,cex=0.75,col=MUTED); mtext("x2",2,0.6,cex=0.8,col=MUTED)
  tuned_text(tuned)
  panel_title("Classification: decision regions",sub)
  # regression
  par(mar=c(3.2,2.4,3.2,1))
  plot(reg$x,reg$y,pch=16,cex=0.65,col="#7d8a93",axes=FALSE,xlab="",ylab="",ylim=c(-1.6,2.9))
  lines(xr$x,truth(xr$x),lty=2,col="#9aa6ae",lwd=1.3)
  tuned<-""; fitted_ok<-FALSE
  if(is.null(mr)){
    sub<-"classification only"
    rect(1.2,0.25,8.8,0.95,col="white",border=BORDER)
    text(5,0.6,"Naive Bayes predicts classes only",col=INK,cex=0.85)
  }else if(!inherits(mr,"try-error")){
    lines(xr$x,pr,col=COL_A,lwd=2.4)
    rmse<-sqrt(mean((predict(mr,reg[,"x",drop=FALSE])-reg$y)^2))
    sub<-sprintf("training RMSE %.2f",rmse); tuned<-tune_label(mr); fitted_ok<-TRUE
  }else{
    sub<-"not shown"
    if(method=="pcaNNet"){
      rect(0.6,0.25,9.4,0.95,col="white",border=BORDER)
      text(5,0.6,"one predictor: no principal components to extract",col=INK,cex=0.85)
    }
  }
  box(col=BORDER)
  mtext("x",1,0.2,cex=0.75,col=MUTED); mtext("y",2,0.6,cex=0.8,col=MUTED)
  tuned_text(tuned)
  legend("topleft",if(fitted_ok) c("fitted","true function") else "true function",lty=if(fitted_ok) c(1,2) else 2,
         lwd=if(fitted_ok) c(2.4,1.3) else 1.3,col=if(fitted_ok) c(COL_A,"#9aa6ae") else "#9aa6ae",bty="n",cex=0.78,text.col=MUTED)
  panel_title("Regression: fitted curve",sub)
  dev.off()
}

models<-c("rf","gbm","cforest","rpart","evtree","nb","knn","xyf","glm","gaussprRadial","svmLinear","svmRadial",
          "svmRadialCost","dnn","avNNet","nnet","pcaNNet","monmlp","mlpML")
if(!is.null(only)) models<-intersect(models,only)
for(m in models){
  cat(m,"\n")
  suppressWarnings(suppressMessages(draw_algorithm(m,file.path(out,"sl-algorithms",paste0(m,".png")))))
}

# ---- overview: model complexity, training error and cross-validated error (k-nearest neighbours)
if(is.null(only)||"overview"%in%only){
  ks<-c(1,3,5,9,15,25,41,61,91)
  set.seed(3)
  folds<-caret::createFolds(cls$y,k=5)
  res<-t(sapply(ks,function(k){
    tr<-mean(caret::knn3Train(cls[,1:2],cls[,1:2],cls$y,k=k)!=cls$y)
    cv<-mean(sapply(folds,function(f) mean(caret::knn3Train(cls[-f,1:2],cls[f,1:2],cls$y[-f],k=k)!=cls$y[f])))
    c(train=tr,cv=cv)
  }))
  kbest<-ks[which.min(res[,"cv"])]
  ragg::agg_png(file.path(out,"sl-overview.png"),width=1100,height=360,res=110,background="white")
  layout(matrix(1:4,1),widths=c(1.45,1,1,1))
  par(mar=c(3.4,3.4,3.2,1.2))
  xx<-seq_along(ks)
  plot(xx,res[,"cv"],type="n",ylim=c(0,max(res)*1.08),axes=FALSE,xlab="",ylab="")
  axis(1,at=xx,labels=ks,col=BORDER,col.axis=MUTED,cex.axis=0.8,tcl=-0.25)
  axis(2,col=BORDER,col.axis=MUTED,cex.axis=0.8,las=1,tcl=-0.25)
  lines(xx,res[,"train"],col="#9aa6ae",lwd=2,type="b",pch=16,cex=0.7)
  lines(xx,res[,"cv"],col=COL_B,lwd=2.4,type="b",pch=16,cex=0.8)
  abline(v=match(kbest,ks),lty=3,col=INK)
  mtext("k (number of neighbours): flexible  <-->  rigid",1,2.2,cex=0.72,col=MUTED)
  mtext("error rate",2,2.4,cex=0.75,col=MUTED)
  legend("topleft",c("training error","cross-validated error"),col=c("#9aa6ae",COL_B),lwd=c(2,2.4),bty="n",cex=0.8,text.col=MUTED)
  mtext("(a) Tuning k",3,1.5,adj=0,font=2,cex=0.95,col=INK)
  mtext("pick the lowest resampled (CV) error",3,0.4,adj=0,cex=0.74,col=MUTED)
  for(k in c(1,kbest,91)){
    par(mar=c(1.2,1,3.2,1))
    p<-caret::knn3Train(cls[,1:2],grid,cls$y,k=k)
    z<-matrix(as.numeric(p=="B"),length(gx),length(gy))
    plot(NA,xlim=range(gx),ylim=range(gy),axes=FALSE,xlab="",ylab="",asp=1)
    image(gx,gy,z,col=c(REG_A,REG_B),add=TRUE,useRaster=TRUE)
    contour(gx,gy,z,levels=0.5,drawlabels=FALSE,add=TRUE,col=INK,lwd=1.2)
    points(cls$x1,cls$x2,pch=21,bg=ifelse(cls$y=="A",COL_A,COL_B),col="white",cex=0.75,lwd=0.5)
    rect(min(gx),min(gy),max(gx),max(gy),border=BORDER)
    lab<-if(k==1) "(b) k = 1: overfits" else if(k==91) "(d) k = 91: underfits" else sprintf("(c) k = %d: best CV error",k)
    sub<-if(k==1) "memorises the noise" else if(k==91) "misses the curved boundary" else "follows the real boundary"
    mtext(lab,3,1.5,adj=0,font=2,cex=0.95,col=INK)
    mtext(sub,3,0.4,adj=0,cex=0.74,col=MUTED)
  }
  dev.off()
  cat("overview: best k =",kbest,"\n")
}
