# Didactic figure of the Data Bank help window (app: inst/www/databank-help.png; user guide: images/databank-help.png).
# A mock of the Data Bank toolbar (Datalist picker + attribute buttons) and one card per button.
# HTML + inline SVG rendered by headless Chrome at 2x, in the style of the other concept figures.
# Usage: Rscript fig_databank.R <app inst/www folder> <help images folder>
args<-commandArgs(TRUE)
out_dirs<-if(length(args)) args else c(".",".")
CHROME<-"C:/Program Files/Google/Chrome/Application/chrome.exe"
FA_CSS<-normalizePath(system.file("fontawesome/css/all.min.css",package="fontawesome"),winslash="/")
SUP_ICON<-normalizePath(file.path(out_dirs[1],"sup_icon2.png"),winslash="/",mustWork=FALSE)
INK<-"#1f2a33"; MUTED<-"#5f6b75"; GRID<-"#dfe5ea"; LIGHT<-"#9aa7b0"
PAL<-c("#0B88A8","#D9822B","#8E5EA2","#4d9221")
HL<-PAL[2]   # the highlighted observation (the same row in every attribute)
W<-820

svg<-function(w,h,body) sprintf('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">%s</svg>',w,h,w,h,body)
rc<-function(x,y,w,h,fill,stroke="none",rx=0) sprintf('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" stroke="%s"/>',x,y,w,h,rx,fill,stroke)
tx<-function(x,y,s,size=9,col=INK,anchor="middle",weight=400) sprintf('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s">%s</text>',x,y,size,col,anchor,weight,s)

# ---- mini illustrations (170 x 66)
MW<-170; MH<-66
mini_table<-function(cols,cells,hl_row=2,chip=FALSE){
  nc<-length(cols); nr<-nrow(cells); cw<-(MW-30)/nc; rh<-12; x0<-30; y0<-4
  s<-rc(x0,y0,MW-30,rh,"#e4e9ed")
  s<-paste0(s,paste0(tx(x0+cw*(seq_len(nc)-0.5),y0+9,cols,8,MUTED,weight=600),collapse=""))
  for(i in seq_len(nr)){
    y<-y0+rh*i
    if(i==hl_row) s<-paste0(s,rc(0,y,MW,rh,HL,"none",2),"")
    s<-paste0(s,tx(14,y+9,paste0("S",i),8,if(i==hl_row) "white" else MUTED,weight=600))
    for(j in seq_len(nc)){
      v<-cells[i,j]
      if(chip&&!i==hl_row){
        col<-c("Site A"=PAL[1],"Site B"=PAL[3],"Site C"=PAL[4],Dry=MUTED,Wet=PAL[1])[[v]]
        s<-paste0(s,rc(x0+cw*(j-1)+6,y+2,cw-12,rh-4,col,"none",4),tx(x0+cw*(j-0.5),y+9,v,7.5,"white",weight=600))
      } else s<-paste0(s,tx(x0+cw*(j-0.5),y+9,v,8,if(i==hl_row) "white" else INK))
    }
    s<-paste0(s,sprintf('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>',y+rh,MW,y+rh,GRID))
  }
  svg(MW,MH,s)
}
m_numeric<-function() mini_table(c("Sand","Mud","TOC","Depth"),
  rbind(c("62.1","37.9","0.8","4.2"),c("18.4","81.6","2.3","9.7"),c("45.0","55.0","1.1","6.0"),c("71.3","28.7","0.5","3.1")))
m_factor<-function() mini_table(c("Site","Season"),
  rbind(c("Site A","Dry"),c("Site B","Wet"),c("Site B","Dry"),c("Site C","Wet")),chip=TRUE)
m_coords<-function(){
  set.seed(4); x<-c(30,48,66,84,40,98,120,140,110,75); y<-c(14,22,30,18,44,40,26,38,52,50)
  coast<-'<path d="M0,6 C30,8 50,2 70,6 S120,12 150,4 L170,4" fill="none" stroke="#9aa7b0" stroke-width="1.2"/>'
  pts<-paste0(sprintf('<circle cx="%d" cy="%d" r="3.4" fill="%s" fill-opacity="0.85"/>',x,y,PAL[1]),collapse="")
  hl<-sprintf('<circle cx="%d" cy="%d" r="5" fill="%s" stroke="white" stroke-width="1.5"/>',x[2],y[2],HL)
  lab<-paste0(tx(x[2]+8,y[2]-5,"S2",8,HL,"start",700),tx(MW-2,MH-3,"Longitude, Latitude",8,MUTED,"end"))
  svg(MW,MH,paste0(coast,pts,hl,lab))
}
m_temporal<-function(){
  y<-34; xs<-c(14,38,62,86,110,134,158)
  s<-paste0(sprintf('<line x1="6" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>',y,MW-6,y,LIGHT),
            paste0(sprintf('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s"/>',xs,y-5,xs,y+5,LIGHT),collapse=""),
            paste0(sprintf('<circle cx="%d" cy="%d" r="3.4" fill="%s"/>',xs[c(1,3,4,6)],y,PAL[1]),collapse=""),
            sprintf('<circle cx="%d" cy="%d" r="5" fill="%s" stroke="white" stroke-width="1.5"/>',xs[2],y,HL),
            tx(xs[2],y-10,"S2",8,HL,weight=700),tx(xs[1],y+18,"2019",8,MUTED),tx(xs[4],y+18,"2020",8,MUTED),tx(xs[7],y+18,"2021",8,MUTED))
  svg(MW,MH,s)
}
m_shapes<-function(){
  base<-'<path d="M20,60 L20,36 C26,30 22,22 30,16 C38,10 34,6 44,4 L120,4 C116,14 126,18 120,26 C114,34 124,40 118,48 L118,60 Z" fill="#e4e9ed" stroke="#5f6b75" stroke-width="1"/>'
  layer<-'<path d="M120,26 C134,22 146,30 150,40 C154,50 140,58 132,54 C124,50 118,44 120,26 Z" fill="none" stroke="#0B88A8" stroke-width="1.4" stroke-dasharray="3 2"/>'
  lab<-paste0(tx(60,36,"Base shape",8,MUTED),tx(150,62,"Layer",8,PAL[1]))
  svg(MW,MH,paste0(base,layer,lab))
}
m_som<-function(){
  cols<-grDevices::colorRampPalette(c("#d7eef3",PAL[1],"#063f4e"))(9)
  s<-""; r<-6.4; dx<-r*sqrt(3)
  for(i in 0:4) for(j in 0:8){
    cx<-26+j*dx+(i%%2)*dx/2; cy<-10+i*r*1.5
    a<-seq(30,330,60)*pi/180
    k<-1+((i+j)%%9)
    s<-paste0(s,sprintf('<polygon points="%s" fill="%s" stroke="white" stroke-width="0.8"/>',paste(sprintf("%.1f,%.1f",cx+r*cos(a),cy+r*sin(a)),collapse=" "),cols[k]))
  }
  svg(MW,MH,s)
}
m_supervised<-function(){
  m<-c("RF","SVM","kNN"); v<-c(0.86,0.79,0.72)
  s<-""
  for(i in 1:3){ y<-6+(i-1)*18
    s<-paste0(s,tx(22,y+10,m[i],8.5,INK,"end",600),rc(28,y,120*v[i],12,PAL[c(1,3,4)][i],"none",2),tx(32+120*v[i],y+10,sprintf("%.2f",v[i]),8,MUTED,"start"))}
  s<-paste0(s,tx(MW-2,MH-3,"Accuracy",8,MUTED,"end"))
  svg(MW,MH,s)
}
m_comments<-function(){
  s<-paste0(rc(14,4,142,56,"#fffdf3","#e6dcb4",4),
            tx(22,18,"Sampled in 2019, 2 replicates.",8,INK,"start"),
            tx(22,31,"S7 removed: flooded core.",8,INK,"start"),
            tx(22,44,"Mud = silt + clay (%).",8,INK,"start"))
  svg(MW,MH,s)
}

cards<-list(
  list(icon='<i class="fas fa-archive"></i>',name="Numeric-Attribute",mini=m_numeric(),
       desc="The data table: one row per observation, one column per numeric variable. Cells can be edited."),
  list(icon='<i class="fas fa-boxes"></i>',name="Factor-Attribute",mini=m_factor(),
       desc="Grouping variables (site, season, treatment...) of the same observations."),
  list(icon='<i class="fas fa-map-marker-alt"></i>',name="Coords-Attribute",mini=m_coords(),
       desc="Longitude and latitude of each observation, used by the maps."),
  list(icon='<i class="far fa-calendar-alt"></i>',name="Temporal-Attribute",mini=m_temporal(),opt=TRUE,
       desc="Date or time of each observation."),
  list(icon='<i class="far fa-map"></i>',name="Shapes-Attribute",mini=m_shapes(),
       desc="Base and layer shapes (coastline, areas) drawn under the maps."),
  list(icon='<i class="fas fa-braille"></i>',name="SOM-Attribute",mini=m_som(),opt=TRUE,
       desc="Self-organizing maps trained on this Datalist."),
  list(icon=sprintf('<img src="file:///%s" style="height:15px;width:18px;vertical-align:-2px">',SUP_ICON),name="Supervised Models",mini=m_supervised(),opt=TRUE,
       desc="Models trained on this Datalist (classification or regression) and their metrics."),
  list(icon='<i class="fas fa-comment"></i>',name="Comments",mini=m_comments(),
       desc="Free notes saved with the Datalist.")
)
card_html<-function(cd,i) paste0(
  '<div class="card"><div class="ch"><span class="num">',i,'</span>',cd$icon,'<b>',cd$name,'</b></div>',
  '<div class="mini">',cd$mini,'</div><div class="desc">',cd$desc,
  if(isTRUE(cd$opt)) '<span class="opt">only when the Datalist has it</span>' else "",'</div></div>')
buttons<-paste0(vapply(seq_along(cards),function(i) sprintf('<span class="btn%s">%s<sup>%d</sup></span>',if(i==1) " on" else "",cards[[i]]$icon,i),""),collapse="")

css<-paste0("
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body{margin:0;background:white;font-family:'IBM Plex Sans',Arial,sans-serif;color:",INK,";}
.wrap{width:",W,"px;padding:0;}
.top{display:flex;gap:18px;align-items:flex-start;}
.app{border:1px solid #cfd6dc;border-radius:6px;overflow:visible;width:470px;background:#fff;}
.bar{background:#374061;color:white;font-size:12.5px;font-weight:600;padding:6px 10px;border-radius:5px 5px 0 0;}
.tools{display:flex;gap:8px;padding:12px 10px 14px 10px;align-items:center;position:relative;}
.picker{border:1.5px solid ",PAL[2],";border-radius:4px;padding:4px 8px;font-size:12px;width:112px;display:flex;justify-content:space-between;background:#fff;}
.drop{position:absolute;left:10px;top:44px;width:130px;border:1px solid #cfd6dc;border-radius:4px;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.12);font-size:11.5px;}
.drop div{padding:3px 8px;} .drop .sel{background:#e8f3f6;font-weight:600;}
.btns{display:flex;border:1.5px solid ",PAL[1],";border-radius:5px;}
.btn{width:33px;height:28px;display:flex;align-items:center;justify-content:center;font-size:13px;color:#333;border-right:1px solid #dfe5ea;position:relative;}
.btn:last-child{border-right:none;} .btn.on{background:#dfe9f5;}
.btn sup{position:absolute;right:2px;top:-1px;font-size:8px;color:",PAL[1],";font-weight:700;}
.steps{flex:1;font-size:12.5px;line-height:1.45;}
.step{display:flex;gap:8px;margin-bottom:9px;} .badge{flex:none;width:20px;height:20px;border-radius:50%;color:white;font-weight:700;font-size:12px;display:flex;align-items:center;justify-content:center;}
.space{height:62px;}
h3{font-size:13.5px;margin:6px 0 8px 0;}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;}
.card{background:#f6f8f9;border:1px solid #d5dde3;border-radius:8px;padding:8px 9px 9px 9px;}
.ch{display:flex;align-items:center;gap:6px;font-size:12px;} .ch i{color:#333;width:16px;text-align:center;}
.num{font-size:9.5px;font-weight:700;color:",PAL[1],";}
.mini{background:white;border:1px solid #e3e8ec;border-radius:4px;margin:7px 0 6px 0;display:flex;justify-content:center;padding:3px 0;}
.desc{font-size:11px;color:",MUTED,";line-height:1.35;}
.opt{display:block;margin-top:4px;font-size:10px;font-style:italic;color:",PAL[3],";}
.note{margin-top:10px;font-size:11.5px;color:",INK,";display:flex;gap:8px;align-items:center;}
.dot{flex:none;width:12px;height:12px;border-radius:3px;background:",HL,";}
")
html<-paste0('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="file:///',FA_CSS,'"><style>',css,'</style></head><body><div class="wrap">',
  '<div class="top"><div class="app"><div class="bar">Datalist Attributes</div><div class="tools">',
  '<div class="picker"><span>nema_araca</span><span>&#9662;</span></div>',
  '<div class="btns">',buttons,'</div>',
  '<div class="drop"><div>envi_araca</div><div class="sel">nema_araca</div><div>drivers_fza</div></div>',
  '</div><div class="space"></div></div>',
  '<div class="steps">',
  '<div class="step"><span class="badge" style="background:',PAL[2],'">1</span><span><b>Choose a Datalist</b> in the picker. Everything below refers to this Datalist.</span></div>',
  '<div class="step"><span class="badge" style="background:',PAL[1],'">2</span><span><b>Go through the buttons</b>: each one shows one attribute of the Datalist (hover for its name).</span></div>',
  '<div class="step"><span class="badge" style="background:',MUTED,'">3</span><span><b>Download</b> the table (or the shapes plot) from the link at the top right of the view.</span></div>',
  '</div></div>',
  '<h3>What each button shows</h3><div class="grid">',
  paste0(vapply(seq_along(cards),function(i) card_html(cards[[i]],i),""),collapse=""),'</div>',
  '<div class="note"><span class="dot"></span><span>All attributes of a Datalist share the same rows: observation <b>S2</b> in the Numeric table is S2 in the Factor table, on the map and on the timeline.</span></div>',
  '</div></body></html>')

H<-640
tmp<-tempfile(fileext=".html"); writeLines(html,tmp,useBytes=TRUE)
png<-tempfile(fileext=".png")
system2(CHROME,c("--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2",
                 sprintf("--window-size=%d,%d",W,H),"--allow-file-access-from-files","--virtual-time-budget=6000",
                 paste0('--screenshot="',png,'"'),paste0("file:///",normalizePath(tmp,winslash="/"))),stdout=FALSE,stderr=FALSE)
# trim the white space at the bottom
im<-png::readPNG(png); rows<-which(apply(im[,,1:3],1,function(r) any(r<0.98)))
im<-im[1:min(dim(im)[1],max(rows)+16),,,drop=FALSE]
for(d in out_dirs) png::writePNG(im,file.path(d,"databank-help.png"))
cat("databank-help.png",dim(im)[2],"x",dim(im)[1],"\n")
