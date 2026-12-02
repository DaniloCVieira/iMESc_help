# Frames of the SOM training animation (images/som-training.gif); assembled by som_training_gif.py.
# Usage: Rscript som_training_anim.R <frames dir>
# Part 1 shows one online update on the starting codebook (observation, BMU, neighbours within the
# radius, move towards the observation; the movement is enlarged for display). Part 2 shows the real
# states of a kohonen::som run, rebuilt in pieces that continue from the previous codes with the
# linear alpha/radius schedule of the full run (as recreate_som() of the app, funs_somplot.R).
args<-commandArgs(TRUE)
out<-args[1]
dir.create(out,showWarnings=FALSE)
unlink(list.files(out,full.names=TRUE))

set.seed(21)
X<-rbind(cbind(rnorm(110,2,0.55),rnorm(110,2,0.5)),
         cbind(rnorm(90,6,0.6),rnorm(90,4.6,0.55)),
         cbind(rnorm(80,2.6,0.5),rnorm(80,6.4,0.45)))
colnames(X)<-c("x1","x2")
grid<-kohonen::somgrid(7,5,"hexagonal",neighbourhood.fct="gaussian")
ud<-kohonen::unit.distances(grid)
R<-60
alpha<-c(0.05,0.01)
radius<-c(as.numeric(stats::quantile(ud,2/3)),0)
init<-X[sample(nrow(X),nrow(grid$pts)),,drop=FALSE]
alpha_at<-function(k) alpha[1]-(alpha[1]-alpha[2])*k/R
radius_at<-function(k) radius[1]-(radius[1]-radius[2])*k/R

# real run in pieces
cuts<-c(1,2,3,4,5,6,7,8,10,12,14,16,18,20,23,26,29,32,36,40,44,48,52,56,60)
states<-list(list(codes=init,k=0))
codes<-init
prev<-0
set.seed(99)
for(k in cuts){
  m<-kohonen::som(X,grid,rlen=k-prev,alpha=c(alpha_at(prev),alpha_at(k)),radius=c(radius_at(prev),radius_at(k)),
                  mode="online",init=codes)
  codes<-m$codes[[1]]
  states[[length(states)+1]]<-list(codes=codes,k=k)
  prev<-k
}
full<-{set.seed(99); kohonen::som(X,grid,rlen=R,alpha=alpha,radius=radius,mode="online",init=init)}
cat("pieces equal full run:",isTRUE(all.equal(unname(codes),unname(full$codes[[1]]),tolerance=1e-6)),"\n")

# colours of the neurons by their grid position (shared by the two panels)
gp<-grid$pts
hue<-30+290*(gp[,1]-min(gp[,1]))/diff(range(gp[,1]))
lum<-45+35*(gp[,2]-min(gp[,2]))/diff(range(gp[,2]))
ncol<-grDevices::hcl(hue,55,lum)
nb<-which(ud>0.9&ud<1.1&upper.tri(ud),arr.ind=TRUE)
INK<-"#1f2a33"; MUTED<-"#5f6b75"; ORANGE<-"#FF8A2A"

bmu_of<-function(codes) apply(X,1,function(x) which.min(colSums((t(codes)-x)^2)))
hexagon<-function(cx,cy,r=0.5/cos(pi/6)*1.0){
  a<-seq(pi/6,2*pi+pi/6,length.out=7)[-7]
  list(x=cx+r*cos(a)*0.98,y=cy+r*sin(a)*0.98)
}

frame_no<-0
draw<-function(codes,k,title,sub,x=NULL,bmu=NULL,h=NULL,moved=NULL,hold=1){
  frame_no<<-frame_no+1
  f<-file.path(out,sprintf("f%03d_%d.png",frame_no,hold))
  ragg::agg_png(f,width=1000,height=520,res=110,background="white")
  layout(matrix(c(1,2,3,3),2,byrow=TRUE),heights=c(1,0.2),widths=c(1.05,1))
  par(family="sans",col.axis=MUTED,col.lab=MUTED,fg=MUTED)
  # ---- data space
  par(mar=c(2.2,2.2,3.2,0.8))
  plot(X,pch=16,cex=0.55,col="#b9c3ca",xlab="",ylab="",asp=1,xlim=c(0,8),ylim=c(0.2,8),axes=FALSE)
  box(col="#d5dde3")
  mtext("x1",1,0.6,cex=0.8); mtext("x2",2,0.6,cex=0.8)
  mtext("Data space",3,1.6,adj=0,font=2,cex=1.05,col=INK)
  mtext("observations (grey) and neurons linked to their grid neighbours",3,0.5,adj=0,cex=0.8,col=MUTED)
  segments(codes[nb[,1],1],codes[nb[,1],2],codes[nb[,2],1],codes[nb[,2],2],col="#55646e",lwd=1)
  if(!is.null(h)){
    w<-which(h>0)
    symbols(codes[w,1],codes[w,2],circles=rep(0.16,length(w)),inches=FALSE,add=TRUE,bg=grDevices::adjustcolor(ORANGE,0.25),fg=NA)
  }
  if(!is.null(moved)){
    w<-which(rowSums(abs(moved-codes))>1e-9)
    arrows(codes[w,1],codes[w,2],moved[w,1],moved[w,2],length=0.07,col=ORANGE,lwd=1.8)
  }
  points(codes,pch=21,bg=ncol,col="white",cex=1.35,lwd=0.8)
  if(!is.null(x)){
    if(!is.null(bmu)) segments(x[1],x[2],codes[bmu,1],codes[bmu,2],col=INK,lty=2)
    points(x[1],x[2],pch=23,bg=ORANGE,col=INK,cex=1.7,lwd=1.2)
  }
  if(!is.null(bmu)) points(codes[bmu,1],codes[bmu,2],pch=21,bg=ncol[bmu],col=INK,cex=2,lwd=2.2)
  # ---- the map
  par(mar=c(2.2,0.8,3.2,0.8))
  plot(gp,type="n",asp=1,axes=FALSE,xlab="",ylab="",xlim=range(gp[,1])+c(-0.7,0.7),ylim=range(gp[,2])+c(-0.9,0.7))
  mtext("The map (grid of neurons)",3,1.6,adj=0,font=2,cex=1.05,col=INK)
  mtext("colour = position on the grid; dots = observations on their BMU",3,0.5,adj=0,cex=0.8,col=MUTED)
  for(i in seq_len(nrow(gp))){
    hx<-hexagon(gp[i,1],gp[i,2])
    polygon(hx$x,hx$y,col=ncol[i],border="white",lwd=1.5)
    if(!is.null(h)&&h[i]>0) polygon(hx$x,hx$y,col=grDevices::adjustcolor(ORANGE,0.55*h[i]),border=NA)
  }
  if(!is.null(bmu)){
    hx<-hexagon(gp[bmu,1],gp[bmu,2])
    polygon(hx$x,hx$y,border=INK,lwd=3)
    text(gp[bmu,1],gp[bmu,2],"BMU",cex=0.7,font=2,col=INK)
  }
  if(is.null(x)){
    b<-bmu_of(codes)
    set.seed(3)
    jx<-gp[b,1]+stats::runif(length(b),-0.28,0.28); jy<-gp[b,2]+stats::runif(length(b),-0.28,0.28)
    points(jx,jy,pch=16,cex=0.35,col=grDevices::adjustcolor(INK,0.55))
  }
  # ---- schedule and caption
  par(mar=c(0.6,2.2,0.2,0.8))
  plot(0,0,type="n",xlim=c(0,1),ylim=c(0,1),axes=FALSE,xlab="",ylab="")
  text(0,0.72,title,adj=0,font=2,cex=1.15,col=INK)
  text(0,0.22,sub,adj=0,cex=0.9,col=MUTED)
  dev.off()
}

# ---- part 1: one online update on the starting codebook
r0<-radius_at(0)
xi<-which.min(rowSums((X-matrix(c(5.2,4.2),nrow(X),2,byrow=TRUE))^2))
x<-X[xi,]
bmu<-which.min(colSums((t(init)-x)^2))
d<-ud[bmu,]
h<-ifelse(d<=r0,exp(-d^2/(2*(r0/2)^2)),0)
enl<-8
moved<-init+enl*alpha_at(0)*h*(matrix(x,nrow(init),2,byrow=TRUE)-init)
draw(init,0,"Start: each neuron has a codebook vector, here a random sample of observations",
     "The network is tangled: neighbours on the grid can be far apart in the data space.",hold=3)
draw(init,0,"1. Pick an observation",
     "Online training presents the observations one at a time, in random order.",x=x,hold=2)
draw(init,0,"2. Find its best-matching unit (BMU)",
     "The BMU is the neuron whose codebook vector is closest to the observation.",x=x,bmu=bmu,hold=2)
draw(init,0,sprintf("3. The BMU and its grid neighbours within the radius (%.1f) are updated",r0),
     "With the gaussian neighbourhood, the influence decreases with the distance on the grid (orange).",x=x,bmu=bmu,h=h,hold=3)
draw(init,0,"4. Their codebook vectors move towards the observation",
     sprintf("m <- m + alpha * h * (x - m), alpha = %.2f (arrows enlarged %dx for display).",alpha_at(0),enl),x=x,bmu=bmu,h=h,moved=moved,hold=3)

# ---- part 2: the real training
for(s in states[-1]){
  last<-s$k==R
  draw(s$codes,s$k,
       if(last) "Trained map: neurons that are neighbours on the grid are neighbours in the data space" else
         sprintf("Repeat for every observation, rlen times: iteration %d of %d",s$k,R),
       sprintf("alpha = %.3f, radius = %.2f%s",alpha_at(s$k),radius_at(s$k),
               if(radius_at(s$k)<1) " (below 1: only the BMU is updated)" else ": alpha and radius decrease linearly"),
       hold=if(last) 6 else 1)
}
cat("frames:",frame_no,"\n")
