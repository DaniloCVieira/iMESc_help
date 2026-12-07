# Didactic figure of the SuperSOM help window (app: inst/www/supersom-concept.png; user guide: images/supersom-concept.png).
# Two layers measured on the same observations -> one SOM whose codebook has one part per layer -> clusters and prediction.
# HTML + inline SVG rendered by headless Chrome at 2x, in the style of the other concept figures.
# Usage: Rscript fig_supersom.R <app inst/www folder> <help images folder>
args<-commandArgs(TRUE)
out_dirs<-if(length(args)) args else c(".",".")
CHROME<-"C:/Program Files/Google/Chrome/Application/chrome.exe"
INK<-"#1f2a33"; MUTED<-"#5f6b75"; GRID<-"#dfe5ea"; LIGHT<-"#9aa7b0"
PAL<-c("#0B88A8","#D9822B","#8E5EA2","#4d9221")
L1<-PAL[1]; L2<-PAL[4]; HL<-PAL[2]   # layer 1 (fauna), layer 2 (environment), highlighted observation / BMU
W<-820; CW<-262; CH<-272

svg<-function(w,h,body) sprintf('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">%s</svg>',w,h,w,h,body)
rc<-function(x,y,w,h,fill,stroke="none",rx=0,sw=1) sprintf('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" stroke="%s" stroke-width="%s"/>',x,y,w,h,rx,fill,stroke,sw)
tx<-function(x,y,s,size=9,col=INK,anchor="middle",weight=400,italic=FALSE) sprintf('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s"%s>%s</text>',x,y,size,col,anchor,weight,if(italic) ' font-style="italic"' else "",s)
ln<-function(x1,y1,x2,y2,col=INK,w=1,dash=NULL) sprintf('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>',x1,y1,x2,y2,col,w,if(is.null(dash)) "" else sprintf(' stroke-dasharray="%s"',dash))
arrow<-function(x1,y1,x2,y2,col=INK,w=1.3){ a<-atan2(y2-y1,x2-x1); h<-6
  paste0(ln(x1,y1,x2,y2,col,w),sprintf('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s"/>',x2,y2,x2-h*cos(a-0.4),y2-h*sin(a-0.4),x2-h*cos(a+0.4),y2-h*sin(a+0.4),col))}
hexagon<-function(cx,cy,r,fill,stroke="white",sw=1){ a<-seq(30,330,60)*pi/180
  sprintf('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>',paste(sprintf("%.1f,%.1f",cx+r*cos(a),cy+r*sin(a)),collapse=" "),fill,stroke,sw)}
hexgrid<-function(x0,y0,nr,nc,r,fillfun){ dx<-r*sqrt(3); s<-""; cen<-NULL
  for(i in 0:(nr-1)) for(j in 0:(nc-1)){ cx<-x0+j*dx+(i%%2)*dx/2; cy<-y0+i*r*1.5
    s<-paste0(s,hexagon(cx,cy,r,fillfun(i,j))); cen<-rbind(cen,c(i,j,cx,cy))}
  list(svg=s,cen=cen)}
# a small table: header, row labels, values; hl = highlighted row; head_col = colour of the header
tbl<-function(x0,y0,cols,cells,head_col,cw=26,rh=14,hl=2,rowlab=TRUE,qmark=FALSE){
  nc<-length(cols); s<-rc(x0,y0,cw*nc,rh,head_col,"none",2)
  s<-paste0(s,paste0(tx(x0+cw*(seq_len(nc)-0.5),y0+10,cols,8,"white",weight=600),collapse=""))
  for(i in seq_len(nrow(cells))){ y<-y0+rh*i
    if(!is.na(hl)&&i==hl) s<-paste0(s,rc(x0,y,cw*nc,rh,HL,"none",2))
    if(rowlab) s<-paste0(s,tx(x0-4,y+10,paste0("S",i),8,if(!is.na(hl)&&i==hl) HL else MUTED,"end",600))
    for(j in seq_len(nc)) s<-paste0(s,tx(x0+cw*(j-0.5),y+10,cells[i,j],8,if(!is.na(hl)&&i==hl) "white" else INK,weight=if(qmark) 700 else 400))
    s<-paste0(s,ln(x0,y+rh,x0+cw*nc,y+rh,GRID))}
  s}

# ---- card A: two layers, same rows
fa<-rbind(c("12","0","5"),c("3","40","1"),c("9","2","7"),c("0","31","0"))
en<-rbind(c("21","0.6","4"),c("78","2.4","11"),c("35","0.9","6"),c("82","2.7","12"))
A<-paste0(
  tx(14+39,22,"Layer 1: Fauna",9.5,L1,weight=700),tx(14+39,34,"(species counts)",8.5,MUTED),
  tbl(22,42,c("sp1","sp2","sp3"),fa,L1),
  tx(150+39,22,"Layer 2: Environment",9.5,L2,weight=700),tx(150+39,34,"(Mud %, TOC, Depth)",8.5,MUTED),
  tbl(158,42,c("Mud","TOC","Dep"),en,L2),
  rc(26,124,70,18,"#e8f3f6","none",9),tx(61,137,"weight 0.5",8.5,L1,weight=600),
  rc(162,124,70,18,"#eaf3e2","none",9),tx(197,137,"weight 0.5",8.5,L2,weight=600),
  tx(CW/2,166,"Same observations (rows) in both layers,",9,INK),
  tx(CW/2,179,"different variables, units and scales.",9,INK),
  tx(CW/2,200,"Distances are computed within each layer,",9,MUTED),
  tx(CW/2,213,"then weighted and summed: you decide how",9,MUTED),
  tx(CW/2,226,"much each layer counts.",9,MUTED))

# ---- card B: one map, stacked layers (one plane of codebooks per layer, same grid)
ramp<-function(col) grDevices::colorRampPalette(c("#f2f5f7",col))(100)
NR<-5; NC<-7; RH<-7.6
field1<-function(i,j) (j/(NC-1))*0.75+(1-i/(NR-1))*0.25          # fauna: sp2 increases to the right
field2<-function(i,j) (j/(NC-1))*0.6+(i/(NR-1))*0.25+0.1         # environment: mud increases to the right (similar, not identical)
plane<-function(tx_,ty_,fieldf,col,lab,sub){
  pal<-ramp(col); g<-hexgrid(0,0,NR,NC,RH,function(i,j) pal[max(1,min(100,round(fieldf(i,j)*99)+1))])
  M<-c(1,0,0.7,0.42)   # skew: x' = x + 0.7 y ; y' = 0.42 y
  w<-max(g$cen[,3])+RH*1.2; h<-max(g$cen[,4])+RH*1.2
  s<-paste0(sprintf('<g transform="matrix(%s,%s,%s,%s,%.1f,%.1f)">',M[1],M[2],M[3],M[4],tx_,ty_),
            rc(-RH*1.3,-RH*1.3,w+RH*1.3,h+RH*1.3,"white",col,3,1.2),g$svg,'</g>')
  P<-function(x,y) c(tx_+M[1]*x+M[3]*y,ty_+M[2]*x+M[4]*y)
  list(svg=paste0(s,tx(tx_-RH*1.3-6,ty_+4,lab,8.5,col,"end",700),tx(tx_-RH*1.3-6,ty_+15,sub,7.5,MUTED,"end")),cen=g$cen,P=P)
}
p1<-plane(90,30,field1,L1,"Layer 1","fauna")
p2<-plane(90,94,field2,L2,"Layer 2","environment")
k<-which(p1$cen[,1]==1&p1$cen[,2]==5)
a1<-p1$P(p1$cen[k,3],p1$cen[k,4]); a2<-p2$P(p2$cen[k,3],p2$cen[k,4])
mark<-function(a) sprintf('<ellipse cx="%.1f" cy="%.1f" rx="9" ry="4.6" fill="%s" stroke="white" stroke-width="1.4"/>',a[1],a[2],HL)
B<-paste0(p2$svg,ln(a1[1],a1[2],a2[1],a2[2],HL,1.6,"4 2"),p1$svg,mark(a2),mark(a1),
  sprintf('<text x="%.1f" y="%.1f" font-size="8.5" fill="%s" font-weight="700" stroke="#f6f8f9" stroke-width="4" paint-order="stroke">BMU of S2</text>',a1[1]+12,(a1[2]+a2[2])/2+3,HL),
  tx(CW/2,150,"Same grid, one plane per layer: each neuron",8.5,MUTED),
  tx(CW/2,162,"is a column with one codebook vector per layer.",8.5,MUTED),
  tx(CW/2,192,"BMU of an observation = the column with",9,INK),
  sprintf('<text x="%.1f" y="208" font-size="9.5" text-anchor="middle" fill="%s">smallest <tspan fill="%s" font-weight="700">0.5 d(fauna)</tspan> + <tspan fill="%s" font-weight="700">0.5 d(env)</tspan></text>',CW/2,INK,L1,L2),
  tx(CW/2,224,"Both layers decide where S2 goes.",9,MUTED))

# ---- card C: clusters + prediction of a missing layer
cl<-function(i,j) if(j<=2) "#bfe0e8" else if(i<=2) "#d9c9e3" else "#cfe4c2"
g2<-hexgrid(84,24,4,7,9,cl)
C<-paste0(g2$svg,
  tx(CW/2,90,"Groups with similar fauna",8.5,INK),tx(CW/2,101,"AND similar environment",8.5,INK),
  ln(12,114,CW-12,114,GRID),
  tx(14,132,"New site: only the environment",9,INK,"start",700),
  tbl(40,140,c("sp1","sp2","sp3"),rbind(c("?","?","?")),L1,cw=22,hl=NA,rowlab=FALSE,qmark=TRUE),
  tbl(116,140,c("Mud","TOC","Dep"),rbind(c("80","2.5","11")),L2,cw=22,hl=NA,rowlab=FALSE),
  tx(36,164,"S*",8,MUTED,"end",600),
  arrow(170,174,170,186,MUTED),
  tx(CW/2,200,"BMU found with the environment layer",9,INK),
  tx(CW/2,213,"only; its fauna part is the prediction:",9,INK),
  sprintf('<text x="%.1f" y="230" font-size="9.5" text-anchor="middle" fill="%s" font-weight="700">sp1 = 3,  sp2 = 38,  sp3 = 1</text>',CW/2,L1))

card<-function(n,title,body) paste0('<div class="card"><div class="ct"><span class="n">',n,'</span>',title,'</div>',svg(CW,CH-24,body),'</div>')
css<-paste0("
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body{margin:0;background:white;font-family:'IBM Plex Sans',Arial,sans-serif;color:",INK,";}
.row{display:flex;gap:17px;width:",W,"px;padding:4px;}
.card{background:#f6f8f9;border:1px solid #d5dde3;border-radius:8px;width:",CW,"px;}
.ct{font-size:12.5px;font-weight:700;padding:9px 10px 0 10px;display:flex;gap:7px;align-items:center;}
.n{width:18px;height:18px;border-radius:50%;background:",INK,";color:white;font-size:11px;display:flex;align-items:center;justify-content:center;}
svg{display:block;}
")
html<-paste0('<!doctype html><html><head><meta charset="utf-8"><style>',css,'</style></head><body><div class="row">',
  card(1,"Layers measured on the same sites",A),card(2,"One map, stacked layers",B),card(3,"What you get",C),
  '</div></body></html>')

H<-330
tmp<-tempfile(fileext=".html"); writeLines(html,tmp,useBytes=TRUE)
png<-tempfile(fileext=".png")
system2(CHROME,c("--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2",
                 sprintf("--window-size=%d,%d",W+16,H),"--virtual-time-budget=6000",
                 paste0('--screenshot="',png,'"'),paste0("file:///",normalizePath(tmp,winslash="/"))),stdout=FALSE,stderr=FALSE)
im<-png::readPNG(png); rows<-which(apply(im[,,1:3],1,function(r) any(r<0.98)))
cols<-which(apply(im[,,1:3],2,function(r) any(r<0.98))); im<-im[max(1,min(rows)-6):min(dim(im)[1],max(rows)+6),max(1,min(cols)-6):min(dim(im)[2],max(cols)+6),,drop=FALSE]
for(d in out_dirs) png::writePNG(im,file.path(d,"supersom-concept.png"))
cat("supersom-concept.png",dim(im)[2],"x",dim(im)[1],"\n")
