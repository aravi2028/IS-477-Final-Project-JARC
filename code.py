import pandas as pd, numpy as np, json, re
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_score, KFold
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=pd.read_csv('/mnt/user-data/uploads/338b6172-cleaned_tracks.csv')
R={}
F=['danceability','energy','loudness','speechiness','acousticness','instrumentalness','liveness','valence','tempo','duration_s','mode','key']
R['n']=len(d); R['genres']=d.track_genre.nunique()
R['zero']=int(d.popularity_zero.sum())
nz=d[~d.popularity_zero].copy()
# Q1 correlations
rows=[]
for f in F:
    a=spearmanr(d[f],d.popularity,nan_policy='omit')[0]; b=spearmanr(nz[f],nz.popularity,nan_policy='omit')[0]
    rows.append((f,round(a,3),round(b,3)))
c=pd.DataFrame(rows,columns=['feature','rho_all','rho_nonzero']).sort_values('rho_nonzero',key=abs,ascending=False)
R['corr']=c.to_dict('records')
# interactions
X=nz[['energy','valence','acousticness','loudness']].copy()
X=(X-X.mean())/X.std()
X['energy_x_valence']=X.energy*X.valence; X['acoustic_x_loud']=X.acousticness*X.loudness
y=nz.popularity
import numpy.linalg as la
A=np.column_stack([np.ones(len(X)),X.values]); beta,res,_,_=la.lstsq(A,y,rcond=None)
yhat=A@beta; resid=y-yhat; s2=(resid**2).sum()/(len(y)-A.shape[1]); se=np.sqrt(np.diag(s2*la.inv(A.T@A)))
R['inter']=[(n,round(b,2),round(b/s,2)) for n,b,s in zip(['const']+list(X.columns),beta,se)]
R['inter_r2']=round(1-(resid**2).sum()/((y-y.mean())**2).sum(),4)
# by genre
g=[]
for gen,sub in nz.groupby('track_genre'):
    if len(sub)>=30:
        g.append((gen,len(sub),round(sub.popularity.mean(),1),*[round(spearmanr(sub[f],sub.popularity)[0],2) for f in ['danceability','energy','acousticness','loudness']]))
g=pd.DataFrame(g,columns=['genre','n','mean_pop','danceability','energy','acousticness','loudness'])
R['genre_sign']={f:{'pos':int((g[f]>0.2).sum()),'neg':int((g[f]<-0.2).sum()),'tot':len(g)} for f in ['danceability','energy','acousticness','loudness']}
R['genre_top']=g.sort_values('mean_pop',ascending=False).head(8).to_dict('records')
R['genre_bot']=g.sort_values('mean_pop').head(5).to_dict('records')
R['genre_dance_ex']=g.sort_values('danceability').iloc[[0,1,2,-3,-2,-1]][['genre','n','danceability']].to_dict('records')
# Q2 regression
kf=KFold(5,shuffle=True,random_state=477)
def cv(cols,model):
    D=nz.dropna(subset=[c for c in cols if c in nz]); Xm=pd.get_dummies(D[cols],columns=[c for c in ['track_genre'] if c in cols],drop_first=True).astype(float)
    return round(cross_val_score(model,Xm,D.popularity,cv=kf,scoring='r2').mean(),3), len(D)
base=F+['explicit']
sets={'Audio features only':F,'+ explicit':base,'+ genre':base+['track_genre'],'+ release year (MusicBrainz)':base+['track_genre','release_year'],'+ Last.fm log listeners':base+['track_genre','release_year','log_listeners']}
q2=[]
for k,cols in sets.items():
    lr=cv(cols,LinearRegression()); rf=cv(cols,RandomForestRegressor(300,min_samples_leaf=5,n_jobs=-1,random_state=477))
    q2.append((k,lr[1],lr[0],rf[0]))
R['q2']=q2
# same-sample comparison on rows with release year
D=nz.dropna(subset=['release_year','log_listeners']).copy()
same=[]
for k,cols in sets.items():
    Xm=pd.get_dummies(D[cols],columns=[c for c in ['track_genre'] if c in cols],drop_first=True).astype(float)
    same.append((k,round(cross_val_score(RandomForestRegressor(300,min_samples_leaf=5,n_jobs=-1,random_state=477),Xm,D.popularity,cv=kf,scoring='r2').mean(),3)))
R['q2_same']=same; R['q2_same_n']=len(D)
rf=RandomForestRegressor(300,min_samples_leaf=5,n_jobs=-1,random_state=477).fit(nz[F].fillna(nz[F].median()),nz.popularity)
imp=pd.Series(rf.feature_importances_,F).sort_values(ascending=False).round(3); R['imp']=imp.to_dict()
# Q3
L=d.dropna(subset=['log_listeners'])
R['q3_all']=round(spearmanr(L.popularity,L.listeners)[0],3); R['q3_play']=round(spearmanr(L.popularity,L.playcount)[0],3)
Ln=L[~L.popularity_zero]; R['q3_nz']=round(spearmanr(Ln.popularity,Ln.listeners)[0],3)
R['q3_lp']=round(spearmanr(L.listeners,L.playcount)[0],3)
R['q3_n']=len(L)
z=L[L.popularity_zero]; R['q3_zero_med']=int(z.listeners.median()); R['q3_nz_med']=int(Ln.listeners.median())
gg=[]
for gen,sub in L.groupby('track_genre'):
    if len(sub)>=30: gg.append((gen,len(sub),round(spearmanr(sub.popularity,sub.listeners)[0],2)))
gg=pd.DataFrame(gg,columns=['genre','n','rho']).sort_values('rho')
R['q3_low']=gg.head(5).to_dict('records'); R['q3_high']=gg.tail(5).to_dict('records'); R['q3_med']=round(gg.rho.median(),2)
R['q3_mbconf']={k:round(spearmanr(s.popularity,s.listeners)[0],2) for k,s in L.groupby(L.mb_matched)}
# rank disagreement
L2=Ln.copy(); L2['pr']=L2.popularity.rank(pct=True); L2['lr']=L2.listeners.rank(pct=True); L2['gap']=L2.pr-L2.lr
R['q3_spot_hi']=L2.sort_values('gap',ascending=False).head(5)[['track_name','artists','track_genre','popularity','listeners']].to_dict('records')
R['q3_lfm_hi']=L2.sort_values('gap').head(5)[['track_name','artists','track_genre','popularity','listeners']].to_dict('records')
# Q4
T=d.dropna(subset=['top_tags']).copy(); R['q4_n']=len(T)
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def agree(r):
    tags=[norm(t) for t in r.top_tags.split('|')]; gen=norm(r.track_genre)
    exact=gen in tags; partial=any(gen in t or (t in gen and len(t)>2) for t in tags)
    return pd.Series({'exact':exact,'partial':partial,'top1':tags[0]==gen})
A2=T.join(T.apply(agree,axis=1))
R['q4']={k:round(A2[k].mean()*100,1) for k in ['exact','partial','top1']}
R['q4_genres']=T.track_genre.nunique()
bg=A2.groupby('track_genre').agg(n=('partial','size'),agree=('partial','mean')).query('n>=5').sort_values('agree')
R['q4_bg_low']=bg.head(5).round(2).reset_index().to_dict('records'); R['q4_bg_high']=bg.tail(5).round(2).reset_index().to_dict('records')
tg=pd.Series([t for s in T.top_tags for t in s.split('|')]).value_counts().head(10); R['q4_toptags']=tg.to_dict()
R['q4_pop']=round(T.popularity.mean(),1); R['q4_lst']=int(T.listeners.median()); R['all_lst']=int(L.listeners.median())
json.dump(R,open('/home/claude/analysis/results.json','w'),indent=1,default=str)
# figures
fig,ax=plt.subplots(figsize=(7,4.5)); cc=c.sort_values('rho_nonzero')
ax.barh(cc.feature,cc.rho_nonzero,color=['#c0504d' if v<0 else '#4f81bd' for v in cc.rho_nonzero]); ax.axvline(0,color='k',lw=.8)
ax.set_xlabel('Spearman correlation with Spotify popularity (popularity > 0)'); ax.set_title('Q1: Audio features vs. popularity'); plt.tight_layout(); plt.savefig('/home/claude/analysis/figures/q1_feature_correlations.png',dpi=150)
fig,ax=plt.subplots(figsize=(6.5,4.5)); ax.scatter(L.popularity,L.log_listeners,s=4,alpha=.25,color='#4f81bd')
ax.set_xlabel('Spotify popularity (0–100)'); ax.set_ylabel('log10 Last.fm listeners'); ax.set_title(f'Q3: Spotify vs. Last.fm (Spearman ρ = {R["q3_all"]})'); plt.tight_layout(); plt.savefig('/home/claude/analysis/figures/q3_spotify_vs_lastfm.png',dpi=150)
fig,ax=plt.subplots(figsize=(7,4)); labels=[x[0] for x in q2]; ax.bar(range(len(q2)),[x[2] for x in q2],.38,label='Linear regression'); ax.bar(np.arange(len(q2))+.38,[x[3] for x in q2],.38,label='Random forest')
ax.set_xticks(np.arange(len(q2))+.19); ax.set_xticklabels(labels,rotation=20,ha='right',fontsize=8); ax.set_ylabel('5-fold CV R²'); ax.set_title('Q2: How much popularity variance each feature set explains'); ax.legend(); plt.tight_layout(); plt.savefig('/home/claude/analysis/figures/q2_model_r2.png',dpi=150)
