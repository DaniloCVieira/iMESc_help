# Frames of the SOM training player (images/som-training/fNN.png); written by som_training_frames.py.
# Usage: Rscript som_training_anim.R <frames dir>
# The training is the online algorithm of kohonen (RcppSupersom, src/supersom.cpp of kohonen 3.0.x) written in R,
# so that states can be taken after any observation: an observation drawn at random (with replacement), its BMU,
# gaussian neighbourhood h = exp(-d^2 / (2 r^2)) over all neurons (r = 0.5 when the radius falls below 1),
# alpha and radius decreasing linearly over all the updates. The script checks that the result equals
# kohonen::som with the same seed. Part 1 shows the first update (movements enlarged for display); part 2 shows
# the states after more observations of iteration 1 and then after whole iterations.
args<-commandArgs(TRUE)
out<-args[1]
dir.create(out,showWarnings=FALSE)
unlink(list.files(out,full.names=TRUE))

set.seed(21)
X<-rbind(cbind(rnorm(110,2,0.55),rnorm(110,2,0.5)),
         cbind(rnorm(90,6,0.6),rnorm(90,4.6,0.55)),
         cbind(rnorm(80,2.6,0.5),rnorm(80,6.4,0.45)))
colnames(X)<-c("x1","x2")
n<-nrow(X)
grid<-kohonen::somgrid(7,5,"hexagonal",neighbourhood.fct="gaussian")
ud<-kohonen::unit.distances(grid)
R<-60
alpha<-c(0.05,0.01)
radius<-c(as.numeric(stats::quantile(ud,2/3)),0)
init<-X[sample(n,nrow(grid$pts)),,drop=FALSE]
SEED<-99

# ---- training (online mode of kohonen), keeping the states after the listed updates
steps_in_1<-c(1,5,20,60,140)
epochs<-c(1,2,3,4,5,6,7,8,10,12,14,16,18,20,23,26,29,32,36,40,44,48,52,56,60)
keep<-c(steps_in_1,epochs*n)
tot<-R*n
states<-list()
codes<-init
drawn<-integer(tot)
set.seed(SEED)
for(cur in seq_len(tot)){
  i<-floor(n*stats::runif(1))+1
  b<-which.min(colSums((t(codes)-X[i,])^2))
  f<-(cur-1)/tot
  r<-radius[1]-(radius[1]-radius[2])*f
  if(r<1) r<-0.5
  a<-alpha[1]-(alpha[1]-alpha[2])*f
  h<-exp(-ud[b,]^2/(2*r^2))
  codes<-codes+a*h*(matrix(X[i,],nrow(codes),2,byrow=TRUE)-codes)
  drawn[cur]<-i
  if(cur%in%keep) states[[length(states)+1]]<-list(codes=codes,step=cur,i=i,b=b,a=a,r=r)
}
full<-{set.seed(SEED); kohonen::som(X,grid,rlen=R,alpha=alpha,radius=radius,mode="online",init=init)}
cat("equal to kohonen::som:",isTRUE(all.equal(unname(codes),unname(full$codes[[1]]),tolerance=1e-10)),"\n")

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
draw<-function(codes,title,sub,x=NULL,bmu=NULL,h=NULL,moved=NULL,seen=NULL,last=NULL,hold=1){
  frame_no<<-frame_no+1
  f<-file.path(out,sprintf("f%03d_%d.png",frame_no,hold))
  ragg::agg_png(f,width=1000,height=520,res=110,background="white")
  layout(matrix(c(1,2,3,3),2,byrow=TRUE),heights=c(1,0.2),widths=c(1.05,1))
  par(family="sans",col.axis=MUTED,col.lab=MUTED,fg=MUTED)
  # ---- data space
  par(mar=c(2.2,2.2,3.2,0.8))
  plot(X,pch=16,cex=0.65,col="#98a4ad",xlab="",ylab="",asp=1,xlim=c(0,8),ylim=c(0.2,8),axes=FALSE)
  if(!is.null(seen)) points(X[seen,,drop=FALSE],pch=16,cex=0.7,col="#2f3d47")
  box(col="#d5dde3")
  mtext("x1",1,0.6,cex=0.8); mtext("x2",2,0.6,cex=0.8)
  mtext("Data space",3,1.6,adj=0,font=2,cex=1.05,col=INK)
  mtext(if(is.null(seen)) "observations (grey) and neurons linked to their grid neighbours" else
          "dark = observations drawn so far; lines link grid neighbours",3,0.5,adj=0,cex=0.8,col=MUTED)
  segments(codes[nb[,1],1],codes[nb[,1],2],codes[nb[,2],1],codes[nb[,2],2],col="#55646e",lwd=1)
  if(!is.null(h)) symbols(codes[,1],codes[,2],circles=0.08+0.14*h,inches=FALSE,add=TRUE,
                          bg=grDevices::adjustcolor(ORANGE,0.35),fg=NA)
  if(!is.null(moved)) arrows(codes[,1],codes[,2],moved[,1],moved[,2],length=0.06,col=ORANGE,lwd=1.6)
  points(codes,pch=21,bg=ncol,col="white",cex=1.35,lwd=0.8)
  if(!is.null(x)&&!is.null(bmu)) segments(x[1],x[2],codes[bmu,1],codes[bmu,2],col=INK,lty=2)
  if(!is.null(bmu)) points(codes[bmu,1],codes[bmu,2],pch=21,bg=ncol[bmu],col=INK,cex=2,lwd=2.2)
  if(!is.null(x)) points(x[1],x[2],pch=23,bg=ORANGE,col=INK,cex=1.5,lwd=1.2)
  if(!is.null(last)) points(last[1],last[2],pch=23,bg=ORANGE,col=INK,cex=1.2,lwd=1)
  # ---- the map
  par(mar=c(2.2,0.8,3.2,0.8))
  plot(gp,type="n",asp=1,axes=FALSE,xlab="",ylab="",xlim=range(gp[,1])+c(-0.7,0.7),ylim=range(gp[,2])+c(-0.9,0.7))
  mtext("The map (grid of neurons)",3,1.6,adj=0,font=2,cex=1.05,col=INK)
  mtext(if(is.null(h)) "colour = position on the grid; dots = observations on their BMU" else
          "colour = position on the grid; numbers = neighbourhood weight h",3,0.5,adj=0,cex=0.8,col=MUTED)
  for(i in seq_len(nrow(gp))){
    hx<-hexagon(gp[i,1],gp[i,2])
    polygon(hx$x,hx$y,col=ncol[i],border="white",lwd=1.5)
    if(!is.null(h)) polygon(hx$x,hx$y,col=grDevices::adjustcolor("white",0.55*(1-h[i])),border=NA)
  }
  if(!is.null(h)) text(gp[,1],gp[,2]-if(is.null(bmu)) 0 else 0.18*(seq_len(nrow(gp))==bmu),
                       sprintf("%.2f",h),cex=0.72,col=INK)
  if(!is.null(bmu)){
    hx<-hexagon(gp[bmu,1],gp[bmu,2])
    polygon(hx$x,hx$y,border=INK,lwd=3)
    if(is.null(h)) text(gp[bmu,1],gp[bmu,2],"BMU",cex=0.7,font=2,col=INK) else
      text(gp[bmu,1],gp[bmu,2]+0.2,"BMU",cex=0.62,font=2,col=INK)
  }
  if(is.null(x)){
    b<-bmu_of(codes)
    set.seed(3)
    jx<-gp[b,1]+stats::runif(length(b),-0.28,0.28); jy<-gp[b,2]+stats::runif(length(b),-0.28,0.28)
    points(jx,jy,pch=16,cex=0.35,col=grDevices::adjustcolor(INK,0.55))
  }
  # ---- caption
  par(mar=c(0.6,2.2,0.2,0.8))
  plot(0,0,type="n",xlim=c(0,1),ylim=c(0,1),axes=FALSE,xlab="",ylab="")
  text(0,0.72,title,adj=0,font=2,cex=1.15,col=INK)
  text(0,0.22,sub,adj=0,cex=0.9,col=MUTED)
  dev.off()
}

# ---- part 1: the first update of the training, on the starting codebook
s1<-states[[1]]
x<-X[s1$i,]
h1<-exp(-ud[s1$b,]^2/(2*radius[1]^2))
enl<-8
moved<-init+enl*alpha[1]*h1*(matrix(x,nrow(init),2,byrow=TRUE)-init)
draw(init,"Start: each neuron has a codebook vector, here a random sample of observations",
     "The network is tangled: neighbours on the grid can be far apart in the data space.",hold=3)
draw(init,"1. Draw an observation at random",
     "Online training presents one observation at a time, drawn at random from the data.",x=x,hold=2)
draw(init,"2. Find its best-matching unit (BMU)",
     "The BMU is the neuron whose codebook vector is closest to the observation.",x=x,bmu=s1$b,hold=2)
draw(init,sprintf("3. Weight every neuron by its distance to the BMU on the grid (radius %.2f)",radius[1]),
     "Gaussian neighbourhood: h = exp(-d^2 / (2 radius^2)). With a large radius, even distant neurons get a large weight.",
     x=x,bmu=s1$b,h=h1,hold=3)
draw(init,"4. Every codebook vector moves towards the observation, by alpha * h",
     sprintf("m <- m + alpha * h * (x - m), alpha = %.2f (arrows enlarged %dx for display).",alpha[1],enl),
     x=x,bmu=s1$b,h=h1,moved=moved,hold=3)

# ---- part 2: the next observations of iteration 1, then whole iterations
for(s in states[-1]){
  ep<-s$step/n
  last<-s$step==tot
  if(s$step<n){
    title<-sprintf("5. Repeat with the next observation: %d of %d draws of iteration 1",s$step,n)
    sub<-"Each draw (orange: the last one) pulls the whole network towards it; with a large radius, the network contracts and unfolds."
    seen<-unique(drawn[seq_len(s$step)])
    lastx<-X[s$i,]
  } else {
    lastx<-NULL
    title<-if(last) "Trained map: neurons that are neighbours on the grid are neighbours in the data space" else
      if(ep==1) sprintf("End of iteration 1: %d observations drawn (as many as the data set has)",n) else
        sprintf("Iteration %d of %d (rlen); each iteration draws %d observations",ep,R,n)
    rr<-radius[1]-(radius[1]-radius[2])*s$step/tot
    sub<-sprintf("alpha = %.3f, radius = %.2f%s",alpha[1]-(alpha[1]-alpha[2])*s$step/tot,rr,
                 if(rr<1) " (below 1, kohonen uses 0.5: the direct neighbours of the BMU get h = 0.14)" else
                   ": alpha and radius decrease linearly")
    seen<-NULL
  }
  draw(s$codes,title,sub,seen=seen,last=lastx,hold=if(last) 6 else if(s$step<=n) 2 else 1)
}
cat("frames:",frame_no,"\n")
