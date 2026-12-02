# Data for images/variogram-concepts.png and images/moran-concepts.png, computed with the spatial
# autocorrelation functions of the iMESc app (inst/www/funs_autocorr.R: ac_dist_km, ac_weights, ac_global,
# ac_correlogram, ac_variogram; gstat for the model curves).
# Usage: Rscript fig_spatial_autocorr_data.R <path to funs_autocorr.R> <out.json>
args<-commandArgs(TRUE)
source(args[1])

# ---- (1) semivariogram: log(zinc) of the Meuse topsoil data (sp::meuse), coordinates converted to lon/lat
data(meuse,package="sp")
pts<-sf::st_as_sf(meuse,coords=c("x","y"),crs=28992)
ll<-sf::st_coordinates(sf::st_transform(pts,4326))
coords<-data.frame(lon=ll[,1],lat=ll[,2],row.names=rownames(meuse))
z<-log(meuse$zinc)
v<-ac_variogram(z,coords,cutoff=1.6,n_lags=15,model="Sph")
fit<-attr(v,"fit")
nug<-sum(fit$psill[fit$model=="Nug"])
m<-fit[fit$model!="Nug",][1,]
line<-gstat::variogramLine(fit,maxdist=1.6,n=200)
cat(sprintf("Meuse: nugget %.3f psill %.3f range %.3f km, var %.3f\n",nug,m$psill,m$range,stats::var(z)))

# model shapes: same nugget, partial sill and range parameter a
a<-0.5
shapes<-lapply(c("Sph","Exp","Gau"),function(mod){
  l<-gstat::variogramLine(gstat::vgm(psill=1,model=mod,range=a,nugget=0.15),maxdist=2,n=200)
  list(model=mod,dist=l$dist,gamma=l$gamma)
})

# ---- (2) Moran's I: one simulated field (gstat unconditional simulation, spherical model, range 30 km)
# on a 15 x 15 grid (5 km spacing); the same values in three arrangements
nx<-15
grid<-expand.grid(x=(0:(nx-1))*5,y=(0:(nx-1))*5)
set.seed(11)
g<-gstat::gstat(formula=z~1,locations=~x+y,dummy=TRUE,beta=0,model=gstat::vgm(1,"Sph",30),nmax=40)
sim<-predict(g,newdata=grid,nsim=1)$sim1
co<-data.frame(lon=grid$x/111.32,lat=grid$y/111.32,row.names=paste0("p",seq_len(nrow(grid))))
d<-ac_dist_km(co)
W<-ac_weights(d,type="knn",k=4)
# random: a permutation of the same values
set.seed(5)
rnd<-sample(sim)
# dispersed: highest values on the "black" cells of a checkerboard, lowest on the "white" ones
black<-((grid$x/5+grid$y/5)%%2)==0
srt<-sort(sim,decreasing=TRUE)
disp<-numeric(length(sim))
disp[black]<-sample(srt[seq_len(sum(black))])
disp[!black]<-sample(srt[-seq_len(sum(black))])
glob<-function(x){
  r<-ac_global(x,W,nsim=999,seed=1)
  list(I=r$Observed[1],E=r$Expected[1],p=r[["p (permutation)"]][1])
}
mor<-list(clustered=glob(sim),random=glob(rnd),dispersed=glob(disp))
print(mor)
cg<-ac_correlogram(sim,d,n_classes=10,dmax=52.5,breaks="width",p_adjust="holm",alpha=0.05)
print(cg[,c("from","to","pairs","I","p_adj","significant")])

out<-list(
  vario=list(dist=v$dist,gamma=v$gamma,np=v$np,nugget=nug,psill=m$psill,range=m$range,variance=stats::var(z),
             line=list(dist=line$dist,gamma=line$gamma),n=length(z)),
  shapes=shapes,a=a,
  moran=list(nx=nx,clustered=sim,random=rnd,dispersed=disp,stats=mor),
  correlogram=list(mid=cg$mid,I=cg$I,expected=cg$Expected[1],significant=cg$significant,from=cg$from,to=cg$to)
)
writeLines(jsonlite::toJSON(out,digits=6,auto_unbox=TRUE),args[2])
