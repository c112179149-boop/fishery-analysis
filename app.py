from pathlib import Path
import io
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title='漁業資料分析平台', layout='wide', page_icon='🌊')
st.markdown('''<style>.block-container{max-width:1180px;padding-top:2rem} [data-testid="stMetric"]{border:1px solid #ccdce5;border-radius:14px;padding:16px} </style>''', unsafe_allow_html=True)
st.caption('FISHERY ANALYTICS  /  程式設計期末專題')
st.title('臺灣漁業資料分析平台')
st.write('研究問題：不同魚種的漁獲量如何隨年份變化，各魚種占比有何差異？')
st.sidebar.header('資料與篩選')
source=st.sidebar.file_uploader('上傳自己的 CSV',type=['csv'])
if source is None:
    raw=pd.read_csv(Path(__file__).with_name('demo.csv'))
    st.warning('目前使用模擬資料，僅供功能展示，不代表實際漁業統計。正式報告請上傳真實資料。')
else:
    try:
        b=source.getvalue()
        for enc in ('utf-8-sig','cp950','big5'):
            try:
                raw=pd.read_csv(io.BytesIO(b),encoding=enc); break
            except UnicodeDecodeError: continue
        else: raise ValueError('無法辨識 CSV 編碼')
    except Exception as e:
        st.error(f'讀取失敗：{e}'); st.stop()
    st.info('使用者上傳資料；來源及統計口徑請自行確認。')
with st.expander('原始資料檢核（info / describe）'):
    buf=io.StringIO(); raw.info(buf=buf); st.code(buf.getvalue())
    st.dataframe(raw.head(20),use_container_width=True)
    st.dataframe(raw.describe(include='all'),use_container_width=True)
    st.write('各欄缺失數'); st.dataframe(raw.isna().sum().rename('缺失數'))
if {'field001','field002','field004','field005','field006','field007'}.issubset(raw.columns):
    names={'field004':'大目鮪','field005':'黃鰭鮪','field006':'長鰭鮪','field007':'正鰹','field008':'旗魚類','field009':'鯊魚類','field010':'魷魚','field011':'秋刀魚'}
    r=raw.rename(columns={'field001':'區域','field002':'年份',**names})
    regions=sorted(r['區域'].dropna().astype(str).unique())
    if not regions: st.error('沒有有效洋區'); st.stop()
    region=st.sidebar.selectbox('選擇單一洋區（避免重複加總）',regions)
    r=r[r['區域'].astype(str)==region]
    df=r.melt(id_vars=['年份'],value_vars=[v for v in names.values() if v in r],var_name='魚種',value_name='漁獲量')
else:
    aliases={'year':'年份','species':'魚種','catch':'漁獲量','漁獲量(公噸)':'漁獲量','年別':'年份'}
    df=raw.rename(columns=aliases)
    if not {'年份','魚種','漁獲量'}.issubset(df.columns):
        st.error('CSV 請包含「年份、魚種、漁獲量」三欄，或使用漁業署 G81 原始欄位。'); st.stop()
    df=df[['年份','魚種','漁獲量']].copy()
count=len(df)
df['年份']=pd.to_numeric(df['年份'].astype(str).str.replace('年','',regex=False),errors='coerce')
df['漁獲量']=pd.to_numeric(df['漁獲量'].astype(str).str.replace(',','',regex=False),errors='coerce')
df['魚種']=df['魚種'].astype('string').str.strip()
df=df.dropna(); df=df[(df['漁獲量']>=0)&(df['年份']>0)&(df['年份']%1==0)&(df['魚種']!='')].copy()
df['年份']=df['年份'].astype(int)
with st.expander('資料清理說明'):
    st.write(f'轉換數字欄位、去除空白、剔除缺失值與不合理數值；清理前 {count} 列，清理後 {len(df)} 列。保留重複列，避免誤刪不同來源的合法觀測。')
if df.empty: st.error('沒有可分析資料'); st.stop()
years=sorted(df['年份'].unique()); species=sorted(df['魚種'].unique())
selected=st.sidebar.multiselect('魚種',species,default=species)
if len(years)>1: lo,hi=st.sidebar.select_slider('年份範圍',options=years,value=(years[0],years[-1]))
else: lo=hi=years[0]
f=df[df['年份'].between(lo,hi)&df['魚種'].isin(selected)]
if f.empty: st.info('請選擇至少一個魚種與有資料的年份。'); st.stop()
g=f.groupby(['年份','魚種'],as_index=False)['漁獲量'].sum()
tot=g.groupby('魚種',as_index=False)['漁獲量'].sum().sort_values('漁獲量',ascending=False)
a,b,c=st.columns(3); a.metric('區間漁獲量（公噸）',f'{g["漁獲量"].sum():,.0f}'); b.metric('魚種數',g['魚種'].nunique()); c.metric('觀測年度數',g['年份'].nunique())
colors=['#087F8C','#4469B0','#DA9D49','#708D77','#A477B3','#D16A60']
def chart(fig):
    fig.update_layout(template='plotly_white',margin=dict(l=12,r=12,t=45,b=10),legend_title_text='魚種'); st.plotly_chart(fig,use_container_width=True)
l,r=st.columns(2)
with l:
    chart(px.line(g,x='年份',y='漁獲量',color='魚種',markers=True,title='01  歷年漁獲趨勢',color_discrete_sequence=colors))
with r:
    chart(px.bar(tot,x='魚種',y='漁獲量',color='魚種',title='02  區間漁獲量比較',color_discrete_sequence=colors))
l,r=st.columns(2)
with l:
    if tot['漁獲量'].sum()>0: chart(px.pie(tot,names='魚種',values='漁獲量',hole=.5,title='03  魚種組成占比',color_discrete_sequence=colors))
    else: st.info('總量為零，無法計算占比。')
with r:
    chart(px.histogram(g,x='漁獲量',nbins=12,title='04  年度魚種漁獲量分布',color_discrete_sequence=colors))
st.subheader('分析摘要')
if tot['漁獲量'].sum()>0:
    top=tot.iloc[0]; st.write(f'所選範圍內，{top["魚種"]}的漁獲量最高，約占選定魚種總量的 {top["漁獲量"]/tot["漁獲量"].sum():.1%}。')
st.caption('此結果僅描述選定資料；不能單憑漁獲量推論魚群資源量或因果關係。')
st.subheader('資料表與下載'); st.dataframe(g,use_container_width=True)
st.download_button('下載篩選結果 CSV',g.to_csv(index=False).encode('utf-8-sig'),'fishery_result.csv','text/csv')
st.caption('參考公開資料：農業部漁業署 G81（遠洋洋區別主要魚種漁獲情形）。')
st.markdown('[政府資料開放平臺 G81](https://data.gov.tw/dataset/135844)')
