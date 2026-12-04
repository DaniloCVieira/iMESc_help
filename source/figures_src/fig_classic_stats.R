# Didactic figures of the Classic Statistics help (one per tab), shown in the help modal of each tab
# of the iMESc app (inst/www/cs-concept-<tab>.png) and in the user guide (images/cs-concept-<tab>.png).
# Synthetic data; the statistics written on the figures are computed with base R (stats).
# Inline SVG rendered by headless Chrome at 2x, in the style of the other concept figures.
# Usage: Rscript fig_classic_stats.R <app inst/www folder> <help images folder>
args<-commandArgs(TRUE)
out_dirs<-if(length(args)) args else c(".",".")
CHROME<-"C:/Program Files/Google/Chrome/Application/chrome.exe"
INK<-"#1f2a33"; MUTED<-"#5f6b75"; GRID<-"#dfe5ea"; LIGHT<-"#9aa7b0"
PAL<-c("#0B88A8","#D9822B","#8E5EA2","#4d9221")
W<-820; GAP<-12

# ---- SVG helpers
f<-function(x,d=2) formatC(x,format="f",digits=d)
fp<-function(p) if(p<0.001) "p < 0.001" else paste("p =",f(p,3))
esc<-function(s) gsub("<","&lt;",gsub("&","&amp;",s,fixed=TRUE),fixed=TRUE)
txt<-function(x,y,s,size=11,col=INK,anchor="middle",weight=400,italic=FALSE,halo=FALSE)
  sprintf('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s"%s%s>%s</text>',
          x,y,size,col,anchor,weight,if(italic) ' font-style="italic"' else "",if(halo) ' stroke="#f6f8f9" stroke-width="4" paint-order="stroke"' else "",esc(s))
ln<-function(x1,y1,x2,y2,col=INK,w=1,dash=NULL,op=1)
  paste0(sprintf('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s" stroke-opacity="%s"',x1,y1,x2,y2,col,w,op),
         if(!is.null(dash)) sprintf(' stroke-dasharray="%s"',dash),"/>",collapse="")
pt<-function(x,y,col=PAL[1],r=3.6,fill=col,op=0.9)
  paste0(sprintf('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="1"/>',x,y,r,fill,op,col),collapse="")
rct<-function(x,y,w,h,fill="none",stroke="none",rx=0,op=1)
  paste0(sprintf('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" fill-opacity="%s" stroke="%s"/>',x,y,w,h,rx,fill,op,stroke),collapse="")
pth<-function(x,y,col=INK,w=2,dash=NULL)
  paste0(sprintf('<path d="M%s" fill="none" stroke="%s" stroke-width="%s"',paste(sprintf("%.1f,%.1f",x,y),collapse=" L"),col,w),
         if(!is.null(dash)) sprintf(' stroke-dasharray="%s"',dash),"/>")
arrow<-function(x1,y1,x2,y2,col=INK,w=1.4){
  a<-atan2(y2-y1,x2-x1); h<-6
  paste0(ln(x1,y1,x2,y2,col,w),sprintf('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s"/>',x2,y2,
         x2-h*cos(a-0.4),y2-h*sin(a-0.4),x2-h*cos(a+0.4),y2-h*sin(a+0.4),col))
}
# plotting region of a tile: scales and axes (x and y labels optional)
region<-function(x0,y0,w,h,xlim,ylim,xlab=NULL,ylab=NULL,axes=TRUE){
  X<-function(v) x0+(v-xlim[1])/diff(xlim)*w
  Y<-function(v) y0+h-(v-ylim[1])/diff(ylim)*h
  s<-if(axes) paste0(ln(x0,y0+h,x0+w,y0+h,LIGHT),ln(x0,y0,x0,y0+h,LIGHT)) else ""
  if(!is.null(xlab)) s<-paste0(s,txt(x0+w/2,y0+h+15,xlab,10.5,MUTED))
  if(!is.null(ylab)) s<-paste0(s,sprintf('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">%s</text>',
                                         x0-8,y0+h/2,MUTED,x0-8,y0+h/2,esc(ylab)))
  list(X=X,Y=Y,svg=s)
}
tile<-function(x,w,h,title,sub=NULL,body){
  paste0(sprintf('<g transform="translate(%.1f,0)">',x),
         rct(0.5,0.5,w-1,h-1,"#f6f8f9","#d5dde3",8),
         txt(12,20,title,13,INK,"start",700),
         if(!is.null(sub)) paste0(mapply(function(s,i) txt(12,36+i*14,s,11,MUTED,"start"),sub,seq_along(sub)-1),collapse=""),
         body,"</g>")
}
# a row of tiles of equal width; bodies are functions(w, h) returning SVG
figure<-function(name,h,tiles){
  n<-length(tiles); tw<-(W-GAP*(n-1))/n
  inner<-paste0(vapply(seq_len(n),function(i){ t<-tiles[[i]]; tile((i-1)*(tw+GAP),tw,h,t$title,t$sub,t$body(tw,h)) },""),collapse="")
  svg<-sprintf('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">%s</svg>',W,h,W,h,inner)
  html<-paste0('<!doctype html><html><head><meta charset="utf-8"><style>',
               "@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');",
               "body{margin:0;background:white;} svg{display:block;font-family:'IBM Plex Sans',Arial,sans-serif;}",
               '</style></head><body>',svg,'</body></html>')
  tmp<-normalizePath(file.path(tempdir(),paste0("_cs_",name,".html")),winslash="/",mustWork=FALSE)
  writeLines(html,tmp,useBytes=TRUE)
  png<-normalizePath(file.path(out_dirs[1],paste0("cs-concept-",name,".png")),winslash="/",mustWork=FALSE)
  system2(CHROME,c("--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2",
                   sprintf("--window-size=%d,%d",W,h),"--virtual-time-budget=6000",paste0('--screenshot="',png,'"'),paste0("file:///",tmp)),
          stdout=FALSE,stderr=FALSE)
  if(length(out_dirs)>1) file.copy(png,file.path(out_dirs[2],basename(png)),overwrite=TRUE)
  cat(name,file.exists(png),"\n")
}
TOP<-52   # first y below the title and subtitle lines
# dot strips of groups (list of numeric vectors), with the means as bars
strips<-function(g,w,h,ylim=NULL,labels=names(g),means=TRUE,top=TOP+12,cols=PAL,ylab=NULL,right=16){
  ylim<-ylim%||%range(unlist(g))+c(-1,1)*0.08*diff(range(unlist(g)))
  r<-region(34,top,w-34-right,h-top-30,c(0.5,length(g)+0.5),ylim,ylab=ylab)
  s<-r$svg
  for(i in seq_along(g)){
    set.seed(i); jx<-stats::runif(length(g[[i]]),-0.14,0.14)
    s<-paste0(s,pt(r$X(i+jx),r$Y(g[[i]]),cols[i],3.2,op=0.55),txt(r$X(i),h-14,labels[i],10.5,MUTED))
    if(means) s<-paste0(s,ln(r$X(i-0.28),r$Y(mean(g[[i]])),r$X(i+0.28),r$Y(mean(g[[i]])),cols[i],2.6))
  }
  list(svg=s,r=r)
}
`%||%`<-function(a,b) if(is.null(a)) b else a
qq<-function(x,w,h,col){
  z<-stats::qnorm(stats::ppoints(length(x))); y<-sort(scale(x)[,1])
  lim<-range(c(y,z))*1.1
  r<-region(34,TOP+12,w-50,h-TOP-40,lim,lim,"theoretical quantiles","observed")
  paste0(r$svg,ln(r$X(lim[1]),r$Y(lim[1]),r$X(lim[2]),r$Y(lim[2]),LIGHT,1.2,"4 3"),pt(r$X(z),r$Y(y),col,3))
}
scatter<-function(x,y,w,h,col=PAL[1],line=TRUE,xlab="X",ylab="Y",top=TOP+12,extra=NULL){
  r<-region(34,top,w-50,h-top-30,range(x)+c(-1,1)*0.05*diff(range(x)),range(y)+c(-1,1)*0.08*diff(range(y)),xlab,ylab)
  s<-paste0(r$svg,pt(r$X(x),r$Y(y),col,3,op=0.6))
  if(line){ b<-stats::coef(stats::lm(y~x)); xx<-range(x); s<-paste0(s,ln(r$X(xx[1]),r$Y(b[1]+b[2]*xx[1]),r$X(xx[2]),r$Y(b[1]+b[2]*xx[2]),INK,1.8)) }
  if(!is.null(extra)) s<-paste0(s,extra(r))
  s
}
dir.create(out_dirs[1],showWarnings=FALSE)

# ---- 1. Assumptions
set.seed(11); x_ok<-stats::rnorm(30,10,2); x_sk<-stats::rlnorm(30,1,0.8)
g_eq<-list(A=stats::rnorm(15,5,1),B=stats::rnorm(15,7,1),C=stats::rnorm(15,9,1))
g_un<-list(A=stats::rnorm(15,5,0.4),B=stats::rnorm(15,7,1.3),C=stats::rnorm(15,9,2.6))
fl<-function(g) stats::fligner.test(g)$p.value
figure("as",250,list(
  list(title="Normal",sub=c("points follow the line",paste0("Shapiro-Wilk ",fp(stats::shapiro.test(x_ok)$p.value))),body=function(w,h) qq(x_ok,w,h,PAL[1])),
  list(title="Skewed",sub=c("points curve away from the line",paste0("Shapiro-Wilk ",fp(stats::shapiro.test(x_sk)$p.value))),body=function(w,h) qq(x_sk,w,h,PAL[2])),
  list(title="Equal variances",sub=c("similar spread in every group",paste0("Fligner-Killeen ",fp(fl(g_eq)))),body=function(w,h) strips(g_eq,w,h,c(0,16),means=FALSE)$svg),
  list(title="Unequal variances",sub=c("spread grows with the mean",paste0("Fligner-Killeen ",fp(fl(g_un)))),body=function(w,h) strips(g_un,w,h,c(0,16),means=FALSE)$svg)))

# ---- 2. t tests
set.seed(5); ga<-stats::rnorm(12,10,1.6); gb<-stats::rnorm(12,12.6,1.6)
before<-stats::rnorm(10,10,2.5); after<-before+stats::rnorm(10,1.2,0.6)
tt<-stats::t.test(ga,gb); tp<-stats::t.test(after,before,paired=TRUE)
figure("tg",260,list(
  list(title="Two independent groups",sub=c("t = difference of the means / its standard error",paste0("Welch t = ",f(abs(tt$statistic)),", ",fp(tt$p.value))),
       body=function(w,h){ s<-strips(list(`Group 1`=ga,`Group 2`=gb),w,h,c(5,17))
         paste0(s$svg,arrow(s$r$X(1.5),s$r$Y(mean(ga)),s$r$X(1.5),s$r$Y(mean(gb))),ln(s$r$X(1.28),s$r$Y(mean(ga)),s$r$X(1.5),s$r$Y(mean(ga)),LIGHT,1,"3 3"),
                ln(s$r$X(1.5),s$r$Y(mean(gb)),s$r$X(1.72),s$r$Y(mean(gb)),LIGHT,1,"3 3"),txt(s$r$X(1.5)+6,s$r$Y(mean(c(ga,gb))),"difference",10.5,INK,"start")) }),
  list(title="Paired units (e.g. the same station)",sub=c("paired t: tests the mean of the differences within the units",paste0("paired t = ",f(tp$statistic),", ",fp(tp$p.value))),
       body=function(w,h){ r<-region(34,TOP+12,w-50,h-TOP-42,c(0.5,2.5),c(3,17))
         s<-r$svg
         for(i in seq_along(before)) s<-paste0(s,ln(r$X(1),r$Y(before[i]),r$X(2),r$Y(after[i]),LIGHT,1.1),pt(r$X(1),r$Y(before[i]),PAL[1],3.2),pt(r$X(2),r$Y(after[i]),PAL[2],3.2))
         paste0(s,txt(r$X(1),h-14,"Before",10.5,MUTED),txt(r$X(2),h-14,"After",10.5,MUTED)) })))

# ---- 3. ANOVA
set.seed(8); g1<-list(A=stats::rnorm(10,4.5,1),B=stats::rnorm(10,7,1),C=stats::rnorm(10,9.5,1))
g2<-list(A=stats::rnorm(10,6.2,2),B=stats::rnorm(10,6.8,2),C=stats::rnorm(10,7.4,2))
aovF<-function(g){ d<-data.frame(y=unlist(g),f=rep(names(g),lengths(g))); s<-summary(stats::aov(y~f,d))[[1]]; c(s$`F value`[1],s$`Pr(>F)`[1]) }
anova_body<-function(g) function(w,h){
  # labels in a right margin: the overall mean below its line, "between" above the arrow
  s<-strips(g,w,h,c(0,14),right=96); r<-s$r; gm<-mean(unlist(g)); xe<-r$X(3.5)
  m<-mean(g[[3]])
  out<-paste0(s$svg,ln(r$X(0.5),r$Y(gm),xe+30,r$Y(gm),INK,1.2,"5 4"),txt(xe+6,r$Y(gm)+14,"overall mean",10,MUTED,"start"),
              ln(r$X(3.28),r$Y(m),xe+12,r$Y(m),PAL[3],1,"2 2"),arrow(xe+12,r$Y(gm),xe+12,r$Y(m),PAL[3],1.6),txt(xe+6,r$Y(m)-6,"between",10,PAL[3],"start",600))
  y<-range(g[[1]]); out<-paste0(out,ln(r$X(0.64),r$Y(y[1]),r$X(0.64),r$Y(y[2]),INK,1.4),
                                ln(r$X(0.64)-3,r$Y(y[1]),r$X(0.64)+3,r$Y(y[1]),INK,1.4),ln(r$X(0.64)-3,r$Y(y[2]),r$X(0.64)+3,r$Y(y[2]),INK,1.4),
                                txt(r$X(0.64)-5,r$Y(mean(y))+4,"within",10,INK,"end",600))
  out
}
a1<-aovF(g1); a2<-aovF(g2)
figure("an",270,list(
  list(title="Groups differ: large F",sub=c("F = variation between groups / variation within them",paste0("F = ",f(a1[1],1),", ",fp(a1[2]))),body=anova_body(g1)),
  list(title="Groups overlap: small F",sub=c("the group means differ less than the spread inside the groups",paste0("F = ",f(a2[1],1),", ",fp(a2[2]))),body=anova_body(g2))))

# ---- 4. Correlation (Pearson)
set.seed(3); xc<-stats::runif(35,0,10)
yp<-xc+stats::rnorm(35,0,1.3); y0<-stats::rnorm(35,5,2); yn<-10-0.7*xc+stats::rnorm(35,0,1.8); yq<-(xc-5)^2+stats::rnorm(35,0,1.5)
ct_<-function(x,y) stats::cor.test(x,y)
cor_tile<-function(y,title,sub1,col,line=TRUE) list(title=title,sub=c(sub1,paste0("r = ",f(ct_(xc,y)$estimate),", ",fp(ct_(xc,y)$p.value))),
                                                body=function(w,h) scatter(xc,y,w,h,col,line,xlab="Variable 1",ylab="Variable 2"))
figure("pc",240,list(cor_tile(yp,"Positive","both increase together",PAL[1]),
                     cor_tile(y0,"None","no linear relation",LIGHT),
                     cor_tile(yn,"Negative","one decreases as the other rises",PAL[2]),
                     cor_tile(yq,"Curved","strong relation, but r near 0",PAL[3],FALSE)))

# ---- 5. Regression
set.seed(21); xr<-stats::runif(30,0,10); yr<-2+0.8*xr+stats::rnorm(30,0,1.3); fr<-stats::lm(yr~xr)
xs<-stats::runif(40,0,10); ss<-rep(c("Summer","Winter"),20)
ya<-2+0.7*xs+ifelse(ss=="Winter",3,0)+stats::rnorm(40,0,0.9)
yi<-2+ifelse(ss=="Winter",1.2,0.35)*xs+stats::rnorm(40,0,0.9)
group_lines<-function(y,inter) function(w,h){
  r<-region(34,TOP+12,w-50,h-TOP-42,c(-0.3,10.3),range(y)+c(-1,1),"X","Y")
  s<-r$svg; fit<-if(inter) stats::lm(y~xs*ss) else stats::lm(y~xs+ss)
  for(k in 1:2){ lv<-c("Summer","Winter")[k]; i<-ss==lv
    p<-stats::predict(fit,data.frame(xs=c(0,10),ss=lv))
    s<-paste0(s,pt(r$X(xs[i]),r$Y(y[i]),PAL[k],3,op=0.6),ln(r$X(0),r$Y(p[1]),r$X(10),r$Y(p[2]),PAL[k],2.2),txt(r$X(10),r$Y(p[2])+if(k==1) 16 else -8,lv,10.5,PAL[k],"end",700,halo=TRUE)) }
  s
}
figure("rg",270,list(
  list(title="Simple regression",sub=c("Y ~ X: fitted line; residuals = vertical distances",paste0("R\u00b2 = ",f(summary(fr)$r.squared),", slope = ",f(stats::coef(fr)[2]))),
       body=function(w,h) scatter(xr,yr,w,h,PAL[1],TRUE,extra=function(r){ p<-stats::fitted(fr); paste0(ln(r$X(xr),r$Y(yr),r$X(xr),r$Y(p),PAL[2],1,op=0.7),collapse="") })),
  list(title="Adding a factor (+)",sub=c("Y ~ X + Season","same slope, different intercepts"),body=group_lines(ya,FALSE)),
  list(title="Interaction (*)",sub=c("Y ~ X * Season","the slope of X depends on the season"),body=group_lines(yi,TRUE))))

# ---- 6. GLM
set.seed(4); xg<-stats::runif(40,0,10); cnt<-stats::rpois(40,exp(0.1+0.28*xg)); pa<-stats::rbinom(40,1,stats::plogis(-4+0.8*xg))
gp<-stats::glm(cnt~xg,family=stats::poisson); gb_<-stats::glm(pa~xg,family=stats::binomial); lm0<-stats::lm(cnt~xg)
figure("gl",270,list(
  list(title="Counts: Poisson (log link)",sub=c("the curve never goes below zero; a straight","Gaussian line (dashed) predicts negative counts"),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,c(0,10),c(-4,max(cnt)+1),"X (e.g. organic matter)","count")
         xx<-seq(0,10,length.out=60); b<-stats::coef(lm0)
         paste0(r$svg,ln(r$X(0),r$Y(0),r$X(10),r$Y(0),GRID,1),txt(r$X(0)-4,r$Y(0)+4,"0",10,MUTED,"end"),pt(r$X(xg),r$Y(cnt),PAL[1],3,op=0.6),
                ln(r$X(0),r$Y(b[1]),r$X(10),r$Y(b[1]+10*b[2]),LIGHT,1.6,"5 4"),pth(r$X(xx),r$Y(stats::predict(gp,data.frame(xg=xx),type="response")),INK,2.2)) }),
  list(title="Presence/absence: binomial (logit link)",sub=c("the probability of presence stays between 0 and 1","coefficients are log odds ratios"),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,c(0,10),c(-0.08,1.08),"X","presence (1) / absence (0)")
         set.seed(1); jy<-stats::runif(40,-0.03,0.03); xx<-seq(0,10,length.out=60)
         paste0(r$svg,pt(r$X(xg),r$Y(pa+jy),PAL[2],3,op=0.6),pth(r$X(xx),r$Y(stats::predict(gb_,data.frame(xg=xx),type="response")),INK,2.2)) })))

# ---- 6b. Mixed models (random intercept of the station)
set.seed(8); st<-rep(c("S1","S2","S3","S4"),each=8); sm<-c(2,4,6,8)[as.integer(factor(st))]
xm<-sm+stats::runif(32,-1.6,1.6); ym<-c(9,7,5,3)[as.integer(factor(st))]+0.9*(xm-sm)+stats::rnorm(32,0,0.45)
lm_m<-stats::lm(ym~xm); lme_m<-nlme::lme(ym~xm,random=~1|st,data=data.frame(ym=ym,xm=xm,st=st))
vc<-as.numeric(nlme::VarCorr(lme_m)[,"Variance"]); icc<-vc[1]/sum(vc); fe<-nlme::fixef(lme_m); re<-nlme::ranef(lme_m)[,1]
xlm<-range(xm)+c(-0.3,0.3); ylm<-range(ym)+c(-1,1)
figure("mm",270,list(
  list(title="Ignoring the stations",sub=c("all observations treated as independent:","the variation among stations hides the effect",paste0("slope = ",f(stats::coef(lm_m)[2]),", ",fp(summary(lm_m)$coefficients[2,4])," (misleading)")),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,xlm,ylm,"X (e.g. organic matter)","Y"); b<-stats::coef(lm_m)
         paste0(r$svg,pt(r$X(xm),r$Y(ym),LIGHT,3,op=0.7),ln(r$X(xlm[1]),r$Y(b[1]+b[2]*xlm[1]),r$X(xlm[2]),r$Y(b[1]+b[2]*xlm[2]),INK,2)) }),
  list(title="Random intercept: (1 | station)",sub=c("each station has its own level; the slope is shared",paste0("slope = ",f(fe[2]),"; ICC = ",f(icc)," (share of the variance among stations)")),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,xlm,ylm,"X (e.g. organic matter)","Y"); s<-r$svg
         for(k in 1:4){ i<-st==unique(st)[k]; xx<-range(xm[i]); a<-fe[1]+re[k]
           s<-paste0(s,pt(r$X(xm[i]),r$Y(ym[i]),PAL[k],3,op=0.6),ln(r$X(xx[1]),r$Y(a+fe[2]*xx[1]),r$X(xx[2]),r$Y(a+fe[2]*xx[2]),PAL[k],2.2),
                     txt(r$X(xx[2])+4,r$Y(a+fe[2]*xx[2])+4,unique(st)[k],10.5,PAL[k],"start",700,halo=TRUE)) }
         s })))

# ---- 6c. GAM (smooth response along a gradient)
set.seed(6); xd<-sort(stats::runif(60,0,100)); yd<-stats::rpois(60,exp(0.4+3*exp(-((xd-45)/18)^2)))
gl_d<-stats::glm(yd~xd,family=stats::poisson); gm_d<-mgcv::gam(yd~s(xd),family=stats::poisson,method="REML")
xx_d<-seq(0,100,length.out=100); pr<-mgcv::predict.gam(gm_d,data.frame(xd=xx_d),se.fit=TRUE)
edf<-sum(gm_d$edf[-1]); dev_gl<-1-gl_d$deviance/gl_d$null.deviance; dev_gm<-summary(gm_d)$dev.expl
ylm_d<-c(-1,max(yd)+2)
figure("gm",270,list(
  list(title="GLM: a straight line on the link scale",sub=c("Y ~ depth (Poisson): misses a response that","peaks at intermediate depths",paste0("deviance explained = ",round(100*dev_gl),"%")),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,c(0,100),ylm_d,"depth (m)","count")
         paste0(r$svg,pt(r$X(xd),r$Y(yd),PAL[1],3,op=0.55),pth(r$X(xx_d),r$Y(stats::predict(gl_d,data.frame(xd=xx_d),type="response")),INK,2.2)) }),
  list(title="GAM: smooth term s(depth)",sub=c("the shape is estimated from the data",paste0("edf = ",f(edf,1)," (1 = straight line); deviance explained = ",round(100*dev_gm),"%")),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,c(0,100),ylm_d,"depth (m)","count")
         lo<-exp(pr$fit-1.96*pr$se.fit); hi<-exp(pr$fit+1.96*pr$se.fit)
         band<-sprintf('<path d="M%s Z" fill="%s" fill-opacity="0.18" stroke="none"/>',paste(sprintf("%.1f,%.1f",r$X(c(xx_d,rev(xx_d))),r$Y(c(hi,rev(lo)))),collapse=" L"),PAL[2])
         paste0(r$svg,band,pt(r$X(xd),r$Y(yd),PAL[1],3,op=0.55),pth(r$X(xx_d),r$Y(exp(pr$fit)),PAL[2],2.4)) })))

# ---- 9. Compare models (AICc and Akaike weights)
set.seed(12); xa<-sort(stats::runif(40,0,10)); ya<-2+1.6*xa-0.13*xa^2+stats::rnorm(40,0,0.9)
fits<-list(M1=stats::lm(ya~1),M2=stats::lm(ya~xa),M3=stats::lm(ya~xa+I(xa^2)),M4=stats::lm(ya~xa+I(xa^2)+I(xa^3)))
aicc<-vapply(fits,function(m){ k<-attr(stats::logLik(m),"df"); stats::AIC(m)+2*k*(k+1)/(40-k-1) },numeric(1))
dA<-aicc-min(aicc); wA<-exp(-dA/2)/sum(exp(-dA/2))
labs_cm<-c(M1="M1: Y ~ 1",M2="M2: Y ~ X",M3="M3: Y ~ X + X\u00b2",M4="M4: Y ~ X + X\u00b2 + X\u00b3")
cols_cm<-c(M1=LIGHT,M2=PAL[2],M3=PAL[1],M4=PAL[3])
figure("cm",270,list(
  list(title="Candidate models of the same response",sub=c("fitted to the same observations (colours as in the","weights); AICc = -2 logLik + 2k + small-sample correction"),
       body=function(w,h){ r<-region(34,TOP+26,w-50,h-TOP-56,c(0,10),range(ya)+c(-0.6,0.6),"X","Y"); xx<-seq(0,10,length.out=80)
         s<-paste0(r$svg,pt(r$X(xa),r$Y(ya),LIGHT,3,op=0.55))
         for(m in names(fits)) s<-paste0(s,pth(r$X(xx),r$Y(stats::predict(fits[[m]],data.frame(xa=xx))),cols_cm[[m]],if(m=="M3") 2.6 else 1.8,if(m=="M4") "5 4" else NULL))
         s }),
  list(title="Akaike weights",sub=c("the probability that each model is the best of the set;",paste0("\u0394AICc of M4 = ",f(dA[["M4"]],1),": one parameter more, no better fit")),
       body=function(w,h){ y0<-TOP+34; bh<-(h-y0-24)/4; x0<-150; ww<-w-x0-60; s<-""
         for(i in seq_along(fits)){ m<-names(fits)[i]; yy<-y0+(i-1)*bh
           s<-paste0(s,txt(x0-8,yy+bh*0.55,labs_cm[[m]],10.5,if(m=="M1") MUTED else cols_cm[[m]],"end",700),rct(x0,yy+bh*0.18,max(1,ww*wA[[m]]),bh*0.6,cols_cm[[m]],"none",2,0.85),
                     txt(x0+ww*wA[[m]]+6,yy+bh*0.6,f(wA[[m]]),10.5,MUTED,"start")) }
         s })))

# ---- 7. Two groups (Mann-Whitney / Wilcoxon)
set.seed(9); m1<-stats::rnorm(8,10,1.5); m2<-c(stats::rnorm(7,12.5,1.5),30)
rk<-rank(c(m1,m2),ties.method="first"); grp<-rep(1:2,c(length(m1),length(m2))); mw<-stats::wilcox.test(m1,m2,exact=FALSE)
rank_line<-function(rk,grp,w,h,y0=TOP+40){
  n<-length(rk); X<-function(v) 24+(v-1)/(n-1)*(w-48)
  s<-ln(24,y0,w-24,y0,LIGHT)
  for(i in seq_len(n)) s<-paste0(s,pt(X(rk[i]),y0,PAL[grp[i]],8,PAL[grp[i]],0.85),txt(X(rk[i]),y0+3.5,round(rk[i]),9,"white","middle",700))
  for(k in unique(grp)){ m<-mean(rk[grp==k]); s<-paste0(s,arrow(X(m),y0+42+16*(k-1),X(m),y0+13,PAL[k]),txt(X(m),y0+54+16*(k-1),paste0("mean rank ",f(m,1)),10,PAL[k],"middle",600)) }
  s
}
figure("nt",260,list(
  list(title="Values",sub=c("one extreme value pulls the mean of Group 2","(bars = means)"),body=function(w,h) strips(list(`Group 1`=m1,`Group 2`=m2),w,h,c(5,32))$svg),
  list(title="Ranks",sub=c("Mann-Whitney orders all values and compares the ranks:","the extreme value is just the largest rank",paste0("U = ",f(mw$statistic,0),", ",fp(mw$p.value))),
       body=function(w,h) rank_line(rk,grp,w,h,TOP+52))))

# ---- 8. Several groups (Kruskal-Wallis / Friedman)
set.seed(14); k3<-list(A=stats::rnorm(5,5,1),B=stats::rnorm(5,6.5,1),C=stats::rnorm(5,8.5,1)); kw<-stats::kruskal.test(k3)
blk<-matrix(c(3.1,4.0,5.2, 6.0,6.8,8.1, 1.2,2.5,2.1, 4.4,5.9,6.3, 8.0,9.1,9.9),5,byrow=TRUE,dimnames=list(paste("Site",1:5),c("A","B","C")))
fr_<-stats::friedman.test(blk)
figure("nk",270,list(
  list(title="Kruskal-Wallis: independent groups",sub=c("all values ranked together; compares the mean ranks",paste0("H = ",f(kw$statistic),", ",fp(kw$p.value))),
       body=function(w,h) rank_line(rank(unlist(k3)),rep(1:3,each=5),w,h,TOP+52)),
  list(title="Friedman: groups within blocks",sub=c("values ranked within each block (e.g. site); removes the site effect",paste0("chi\u00b2 = ",f(fr_$statistic),", ",fp(fr_$p.value))),
       body=function(w,h){ cw<-(w-130)/3; y0<-TOP+30; rh<-26; s<-""
         for(j in 1:3) s<-paste0(s,txt(110+(j-0.5)*cw,y0-6,colnames(blk)[j],11,PAL[j],"middle",700))
         for(i in 1:5){ rr<-rank(blk[i,]); s<-paste0(s,txt(16,y0+(i-0.5)*rh+4,rownames(blk)[i],10.5,MUTED,"start"))
           for(j in 1:3) s<-paste0(s,rct(110+(j-1)*cw+2,y0+(i-1)*rh+2,cw-4,rh-4,PAL[j],"none",4,0.12+0.22*rr[j]),
                                   txt(110+(j-0.5)*cw,y0+(i-0.5)*rh+4,paste0(f(blk[i,j],1),"  (rank ",rr[j],")"),10.5,INK)) }
         s })))

# ---- 9. Rank correlation (Spearman / Kendall)
set.seed(2); xn<-sort(stats::runif(25,0,10)); yn2<-exp(0.42*xn)+stats::rnorm(25,0,0.4)
pr<-stats::cor(xn,yn2); sp<-stats::cor(xn,yn2,method="spearman")
figure("nc",250,list(
  list(title="Values: curved but monotonic",sub=c("Y always increases with X, but not along a line",paste0("Pearson r = ",f(pr),";  Spearman rho = ",f(sp))),
       body=function(w,h) scatter(xn,yn2,w,h,PAL[1],TRUE,xlab="Variable 1",ylab="Variable 2")),
  list(title="Ranks",sub=c("Spearman = Pearson correlation of the ranks:","a monotonic relation becomes a straight line"),
       body=function(w,h) scatter(rank(xn),rank(yn2),w,h,PAL[2],TRUE,xlab="rank of Variable 1",ylab="rank of Variable 2"))))

# ---- 10. Contingency tables
obs<-matrix(c(18,9,3, 6,11,17),2,byrow=TRUE,dimnames=list(c("Summer","Winter"),c("Beach","Estuary","Offshore")))
cs<-suppressWarnings(stats::chisq.test(obs)); V<-sqrt(cs$statistic/(sum(obs)*(min(dim(obs))-1)))
table_tile<-function(vals,lab,fill) function(w,h){
  cw<-(w-110)/3; y0<-TOP+34; rh<-52; s<-""
  for(j in 1:3) s<-paste0(s,txt(96+(j-0.5)*cw,y0-8,colnames(obs)[j],11,INK,"middle",600))
  for(i in 1:2){ s<-paste0(s,txt(16,y0+(i-0.5)*rh+4,rownames(obs)[i],11,INK,"start",600))
    for(j in 1:3) s<-paste0(s,rct(96+(j-1)*cw+3,y0+(i-1)*rh+3,cw-6,rh-6,fill(vals[i,j]),"none",5,0.9),txt(96+(j-0.5)*cw,y0+(i-0.5)*rh+4,lab(i,j),11.5,INK)) }
  s
}
blue_orange<-function(v) if(v>0) grDevices::rgb(colorRamp(c("#ffffff","#0B88A8"))(min(1,v/3.5)),maxColorValue=255) else grDevices::rgb(colorRamp(c("#ffffff","#D9822B"))(min(1,-v/3.5)),maxColorValue=255)
figure("ct",250,list(
  list(title="Observed (expected) counts",sub=c("e.g. a taxon found by season and zone; expected = no association"),
       body=table_tile(obs,function(i,j) paste0(obs[i,j],"  (",f(cs$expected[i,j],1),")"),function(v) "#e8eef2")),
  list(title="Standardized residuals",sub=c("blue: more than expected; orange: fewer",paste0("chi\u00b2 = ",f(cs$statistic,1),", ",fp(cs$p.value),", Cramer's V = ",f(V))),
       body=table_tile(cs$stdres,function(i,j) f(cs$stdres[i,j],1),blue_orange))))

# ---- 11. PERMANOVA
set.seed(31)
pm_loc<-lapply(list(c(-2,0),c(1.6,1.4),c(1,-1.8)),function(m) cbind(stats::rnorm(9,m[1],0.6),stats::rnorm(9,m[2],0.6)))
pm_dis<-lapply(list(0.35,0.7,1.6),function(s) scale(cbind(stats::rnorm(9,0,s),stats::rnorm(9,0,s)),scale=FALSE))
pco_tile<-function(gl) function(w,h){
  r<-region(20,TOP+18,w-40,h-TOP-32,c(-4.6,4.6),c(-3.6,3.6),axes=FALSE); s<-paste0(ln(r$X(-4.6),r$Y(0),r$X(4.6),r$Y(0),GRID),ln(r$X(0),r$Y(-3.6),r$X(0),r$Y(3.6),GRID))
  for(k in seq_along(gl)){ m<-colMeans(gl[[k]])
    s<-paste0(s,ln(r$X(gl[[k]][,1]),r$Y(gl[[k]][,2]),r$X(m[1]),r$Y(m[2]),PAL[k],0.8,op=0.45),pt(r$X(gl[[k]][,1]),r$Y(gl[[k]][,2]),PAL[k],3.2,op=0.7),
              sprintf('<path d="M%.1f,%.1f l10,10 M%.1f,%.1f l-10,10" stroke="%s" stroke-width="3"/>',r$X(m[1])-5,r$Y(m[2])-5,r$X(m[1])+5,r$Y(m[2])-5,INK)) }
  paste0(s,txt(w-14,h-10,"PCO 1",10,MUTED,"end"),txt(24,TOP+28,"PCO 2",10,MUTED,"start"))
}
figure("pm",290,list(
  list(title="Location: the centroids differ",sub=c("samples in the space of the chosen distance (\u00d7 = centroid)","pseudo-F = among-centroid / within-group variation"),body=pco_tile(pm_loc)),
  list(title="Dispersion: the spreads differ",sub=c("same centroid, different spread: can also give a significant","PERMANOVA; check it with PERMDISP"),body=pco_tile(pm_dis))))

# ---- 12. ANOSIM
set.seed(12); ao_x<-rbind(cbind(stats::rnorm(4,0,0.7),stats::rnorm(4,0,0.7)),cbind(stats::rnorm(4,2.6,0.7),stats::rnorm(4,0.4,0.7)),cbind(stats::rnorm(4,1.2,0.7),stats::rnorm(4,2.6,0.7)))
ao_g<-rep(1:3,each=4); D<-as.matrix(stats::dist(ao_x)); lt<-lower.tri(D); rD<-D; rD[lt]<-rank(D[lt]); rD[upper.tri(rD)]<-t(rD)[upper.tri(rD)]
wi<-outer(ao_g,ao_g,"==")[lt]; M<-sum(lt); R<-(mean(rD[lt][!wi])-mean(rD[lt][wi]))/(M/2)
figure("ao",300,list(
  list(title="Ranks of the distances",sub=c("12 samples of 3 groups; darker = smaller distance","within groups (outlined blocks) the ranks are small"),
       body=function(w,h){ n<-12; cs_<-min((w-40)/n,(h-TOP-26)/n); x0<-(w-n*cs_)/2; y0<-TOP+14; s<-""
         for(i in 1:n) for(j in 1:n) if(i!=j) s<-paste0(s,rct(x0+(j-1)*cs_,y0+(i-1)*cs_,cs_-1,cs_-1,"#0B88A8","none",0,round(1-0.9*rD[i,j]/M,2)))
         for(k in 1:3) s<-paste0(s,rct(x0+(k-1)*4*cs_,y0+(k-1)*4*cs_,4*cs_-1,4*cs_-1,"none",PAL[k],0),
                                 txt(x0-6,y0+((k-1)*4+2)*cs_+4,LETTERS[k],10.5,PAL[k],"end",700))
         s }),
  list(title="The R statistic",sub=c("R = (mean rank between - mean rank within) / (M/2)",paste0("here R = ",f(R))),
       body=function(w,h){ y0<-TOP+70; X<-function(v) 30+(v+1)/2*(w-60)
         s<-paste0(rct(X(-1),y0-6,X(1)-X(-1),12,"#e8eef2","none",6),rct(X(0),y0-6,X(1)-X(0),12,"#0B88A8","none",6,0.25))
         for(v in c(-1,0,0.5,1)) s<-paste0(s,ln(X(v),y0-10,X(v),y0+10,MUTED,1),txt(X(v),y0+24,f(v,1),10.5,MUTED))
         s<-paste0(s,arrow(X(R),y0-40,X(R),y0-10,PAL[2],2),txt(X(R),y0-46,paste0("R = ",f(R)),11,PAL[2],"middle",700),
                   txt(X(0),y0+44,"0: no difference",10.5,INK),txt(X(1),y0+44,"1: all samples closer",10.5,INK,"end"),
                   txt(X(1),y0+58,"to their own group",10.5,INK,"end"),txt(X(-1),y0+44,"< 0: rare",10.5,INK,"start"))
         s })))

# ---- 13. Mantel
set.seed(17); env<-cbind(stats::runif(9,0,10)); comm<-cbind(env[,1]+stats::rnorm(9,0,1.4),stats::rnorm(9,0,1))
Denv<-as.matrix(stats::dist(env)); Dcom<-as.matrix(stats::dist(comm)); l9<-lower.tri(Denv); mr<-stats::cor(Denv[l9],Dcom[l9])
mini<-function(Dm,x0,y0,cs_,col,lab){ s<-txt(x0+4.5*cs_,y0-6,lab,10.5,col,"middle",700); mx<-max(Dm)
  for(i in 1:9) for(j in 1:9) if(i>j) s<-paste0(s,rct(x0+(j-1)*cs_,y0+(i-1)*cs_,cs_-1,cs_-1,col,"none",0,round(0.1+0.85*Dm[i,j]/mx,2)))
  s }
figure("mt",270,list(
  list(title="Two distance matrices",sub=c("the same samples: distances in composition","and in the environment (or geographic distance);","darker = larger distance"),
       body=function(w,h){ cs_<-min((w-60)/18,(h-TOP-40)/9); paste0(mini(Dcom,20,TOP+30,cs_,PAL[1],"Community"),mini(Denv,w-20-9*cs_,TOP+30,cs_,PAL[2],"Environment")) }),
  list(title="Mantel r",sub=c("correlation between the two sets of pairwise distances;","p-value by permuting the samples",paste0("r = ",f(mr))),
       body=function(w,h) scatter(Denv[l9],Dcom[l9],w,h,PAL[3],TRUE,xlab="environmental distance",ylab="community distance",top=TOP+26))))
