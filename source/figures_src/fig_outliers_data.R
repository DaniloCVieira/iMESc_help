# Data for images/outlier-concepts.png, computed with the Outlier Handling functions of the iMESc app
# (inst/www/funs_pre_treat.R, section "Outlier handling": out_detect, out_univariate, out_mahalanobis, out_treat).
# Usage: Rscript fig_outliers_data.R <path to funs_pre_treat.R> <out.json>
args<-commandArgs(TRUE)
src<-readLines(args[1])
a<-grep("^# ---- Outlier handling",src)[1]
b<-grep("^# ---- Outlier plots",src)[1]-1
eval(parse(text=src[a:b]))

# (a) one variable, three univariate methods with their default k: a gross error masks two moderate outliers
set.seed(3)
xa<-c(round(rnorm(37,10,0.9),2),14.2,14.8,20.5)
da<-data.frame(x=xa,row.names=paste0("s",seq_along(xa)))
uni<-lapply(c(z=3,iqr=1.5,mad=3.5),function(k) NULL)
for(m in names(uni)){
  k<-c(z=3,iqr=1.5,mad=3.5)[[m]]
  r<-out_detect(da,"x",m,k=k)
  uni[[m]]<-list(k=k,lower=r$cells$lower[1],upper=r$cells$upper[1],flag=r$cells$flag)
  cat(sprintf("(a) %-4s k=%.1f limits %.2f - %.2f flagged %s\n",m,k,uni[[m]]$lower,uni[[m]]$upper,paste(xa[uni[[m]]$flag],collapse=" ")))
}

# (b) a seasonal series (cycle of 100 time steps) with a winter spike: Hampel filter (k = 3, half window = 5)
set.seed(4)
tb<-1:150
xb<-round(22+4*sin(2*pi*(tb-25)/100)+rnorm(150,0,0.3),2)
spike<-100                  # winter minimum
xb[spike]<-xb[spike]+5
db<-data.frame(x=xb,row.names=paste0("w",tb))
hb<-out_detect(db,"x","hampel",k=3,window=5,time=tb)
gb<-out_detect(db,"x","mad",k=3.5)
cat(sprintf("(b) spike at t=%d value %.2f; hampel flagged t=%s; global robust z limits %.2f - %.2f, flagged %d\n",
            spike,xb[spike],paste(tb[hb$cells$flag],collapse=","),gb$cells$lower[1],gb$cells$upper[1],sum(gb$cells$flag)))

# (c) two correlated variables; one observation with an unusual combination (Mahalanobis, alpha = 0.025)
set.seed(21)
n<-45
v1<-rnorm(n,0,1)
v2<-0.88*v1+rnorm(n,0,0.45)
v1<-c(v1,1.15); v2<-c(v2,-0.95)
dc<-data.frame(v1=10+2*v1,v2=20+3*v2,row.names=paste0("o",seq_along(v1)))
mc<-out_detect(dc,c("v1","v2"),"maha",alpha=0.025)
uc<-out_detect(dc,c("v1","v2"),"mad",k=3.5)
cat(sprintf("(c) maha flagged %s (D = %s, cutoff D = %.2f); robust z flags %d values\n",
            paste(mc$flags$id,collapse=","),paste(round(mc$flags$distance,2),collapse=","),mc$obs$cutoff[1],sum(uc$cells$flag)))
X<-as.matrix(dc)
mu<-colMeans(X); S<-stats::cov(X)
e<-eigen(S)
th<-seq(0,2*pi,length.out=121)
ell<-t(mu+e$vectors%*%(sqrt(e$values)*rbind(cos(th),sin(th)))*sqrt(mc$obs$chisq_cutoff[1]))
# marginal robust-z limits, to show that each value alone is ordinary
ulim<-unique(uc$cells[,c("variable","lower","upper")])

# (d) treatments: two variables, 40 observations; robust z (k = 3.5); every action applied by out_treat
set.seed(12)
nd<-40
dd<-data.frame(Temperature=round(rnorm(nd,24,0.8),1),Chlorophyll=round(rlnorm(nd,log(1.2),0.25),2),
               row.names=sprintf("S%02d",seq_len(nd)))
dd$Chlorophyll[3]<-9.80     # sensor spike
dd$Temperature[5]<-2.4      # unit / transcription error
rd<-out_detect(dd,c("Temperature","Chlorophyll"),"mad",k=3.5)
fd<-rd$flags
cat("(d) flags:\n"); print(fd[,c("id","variable","value","lower","upper","side")])
acts<-c("na","cap","median","remove")
tr<-lapply(acts,function(a) out_treat(dd,fd,a,vars=rd$vars))
names(tr)<-acts
show<-sprintf("S%02d",1:6)
tab<-lapply(c(list(original=dd),tr),function(d) {
  m<-d[match(show,rownames(d)),,drop=FALSE]
  list(Temperature=m$Temperature,Chlorophyll=m$Chlorophyll,present=show%in%rownames(d))
})
lims<-rd$summary[,c("Variable","Lower_limit","Upper_limit")]
med<-sapply(c("Temperature","Chlorophyll"),function(v){x<-dd[[v]];x[rownames(dd)%in%fd$id[fd$variable==v]]<-NA;median(x,na.rm=TRUE)})
print(lims); print(med)

out<-list(a=list(x=xa,methods=uni),
          b=list(t=tb,x=xb,lower=hb$cells$lower,upper=hb$cells$upper,flag=hb$cells$flag,spike=spike,
                 glower=gb$cells$lower[1],gupper=gb$cells$upper[1],gflag=gb$cells$flag),
          c=list(v1=dc$v1,v2=dc$v2,flag=mc$obs$flag[match(rownames(dc),mc$obs$id)],dist=mc$obs$distance[match(rownames(dc),mc$obs$id)],
                 cutoff=mc$obs$cutoff[1],ell=ell,ulim=ulim),
          d=list(ids=show,tab=tab,flags=fd[,c("id","variable","value","lower","upper","side")],lims=lims,med=as.list(med),n=nd,
                 n_after_remove=nrow(tr$remove)))
writeLines(jsonlite::toJSON(out,digits=6,auto_unbox=TRUE,na="null"),args[2])
