from pathlib import Path
from html import escape
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Discover Maharashtra', page_icon='🧭', layout='centered')
st.markdown('''<style>
.stApp {background: radial-gradient(ellipse at top right,#d7eee7,transparent 45%),#f3f7f6;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1100px;padding-top:3rem;padding-bottom:3rem;}
.hero {position:relative;overflow:hidden;background:linear-gradient(115deg,#103c3b,#087f75);border-radius:28px;padding:46px 38px;color:white;box-shadow:0 16px 40px #104b3926;margin-bottom:14px;}
.hero:after {content:"";position:absolute;width:300px;height:300px;border:45px solid #ffffff13;border-radius:50%;right:-75px;top:-100px;pointer-events:none;}
.hero h1 {color:white;font-size:clamp(32px,5vw,56px);line-height:1.08;margin:12px 0;padding:0;letter-spacing:-1.5px;}
.hero p {color:#d6f4ec;margin:0;font-size:17px;max-width:580px;}
.kicker {font-size:12px;letter-spacing:2.5px;color:#f8d794;font-weight:800;}
.hero-tags {display:flex;gap:9px;flex-wrap:wrap;margin-top:24px;}
.hero-tags span {border:1px solid #ffffff40;background:#ffffff12;padding:7px 13px;border-radius:30px;font-size:13px;color:white;}
[data-testid="stForm"] {background:#fff;border:1px solid #d8e7e2;padding:28px;border-radius:24px;box-shadow:0 12px 36px #143c3210;}
[data-testid="stWidgetLabel"] p {color:#173c39;font-weight:650;font-size:15px;}
[data-baseweb="select"] > div,[data-baseweb="input"] {border-radius:12px;background:#f5f9f8;border-color:#d5e5e0;transition:box-shadow .2s,border-color .2s;}
[data-baseweb="select"] > div:hover,[data-baseweb="input"]:hover {border-color:#087f75;box-shadow:0 0 0 3px #087f7512;}
[data-testid="stFormSubmitButton"] button {background:linear-gradient(100deg,#087f75,#146b58);color:white;border:0;border-radius:13px;min-height:52px;font-weight:750;box-shadow:0 6px 16px #087f752c;transition:transform .2s,box-shadow .2s;}
[data-testid="stFormSubmitButton"] button:hover {background:#095d55;color:white;transform:translateY(-2px);box-shadow:0 10px 20px #087f753a;}
.destination {background:#fff;border:1px solid #d8e7e2;border-left:5px solid #087f75;border-radius:18px;padding:22px;margin:9px 0;box-shadow:0 5px 18px #173c390a;transition:transform .2s,box-shadow .2s;}
.destination:hover {transform:translateY(-3px);box-shadow:0 12px 25px #173c391b;}
.destination h3 {color:#164a43;margin:9px 0;padding:0;font-size:23px;}
.destination p {color:#405e57;margin:7px 0;}
.tag {display:inline-block;background:#dff3ec;color:#08685d;border-radius:20px;padding:5px 12px;font-size:12px;font-weight:700;}
[data-testid="stMetric"] {background:white;border:1px solid #d8e7e2;border-radius:16px;padding:15px;}
[data-testid="stExpander"] {border-radius:12px;background:#fff;}
@media(max-width:600px){.hero{padding:28px 22px}.hero h1{font-size:34px}[data-testid="stForm"]{padding:16px}}
</style>''', unsafe_allow_html=True)

@st.cache_data
def load_data():
    return pd.read_csv(Path(__file__).parent / 'clustered_destinations.csv')

df=load_data()
st.markdown('''<div class="hero"><div class="kicker">YOUR NEXT ADVENTURE STARTS HERE</div><h1>Discover Maharashtra</h1><p>From coastal escapes to historic forts — find a destination that suits your journey.</p><div class="hero-tags"><span>🌊 Coastal escapes</span><span>🏰 Heritage & forts</span><span>🌿 Nature retreats</span></div></div>''', unsafe_allow_html=True)
a,b,c=st.columns(3)
a.metric('Destinations',len(df))
b.metric('Travel regions',df['Dataset Region'].nunique())
c.metric('Place categories',df['Broad Category'].nunique())
st.subheader('Plan your perfect getaway')
st.write('Choose your travel preferences to find matching places in Maharashtra.')

def options(column):
    return ['Any'] + sorted(df[column].dropna().unique().tolist())

with st.form('travel_preferences'):
    region=st.selectbox('Where do you want to travel?', options('Dataset Region'))
    category=st.selectbox('What type of place do you prefer?', options('Broad Category'))
    season=st.selectbox('When do you want to travel?', options('Season Group'))
    fee=st.number_input('Maximum entry fee per person (₹)', min_value=0, value=500, step=50)
    duration=st.slider('Maximum visit duration (hours)', 1, 60, 26)
    submitted=st.form_submit_button('Suggest Destinations', use_container_width=True)

if submitted:
    matches=df.copy()
    for col,val in [('Dataset Region',region),('Broad Category',category),('Season Group',season)]:
        if val!='Any':
            matches=matches[matches[col]==val]
    matches=matches[(matches['Minimum Fee (INR)']<=fee)&(matches['Average Duration (Hours)']<=duration)]
    st.session_state.pop('result_page',None)
    st.session_state['matching_destinations']=matches.sort_values('Place Name')

if 'matching_destinations' in st.session_state:
    matches=st.session_state['matching_destinations']
    st.divider()
    st.subheader('Your matching destinations')
    st.caption(f'{len(matches)} places match your travel preferences.')
    if not matches.empty:
        a,b,c=st.columns(3)
        a.metric('Matching places',len(matches))
        b.metric('Average entry fee',f"₹{matches['Minimum Fee (INR)'].mean():,.0f}")
        c.metric('Average visit',f"{matches['Average Duration (Hours)'].mean():.1f} hrs")
    if matches.empty:
        st.info('No matching places. Try a different region, category, season, budget or duration.')
    else:
        pages=(len(matches)+9)//10
        page=st.selectbox('Results page',range(1,pages+1),key='result_page') if pages>1 else 1
        def safe(value):
            return escape(str(value)) if pd.notna(value) else 'Not available'
        for _,r in matches.iloc[(page-1)*10:page*10].iterrows():
            st.markdown(f'''<div class="destination"><span class="tag">{safe(r['Broad Category'])}</span><h3>{safe(r['Place Name'])}</h3><p>📍 {safe(r['Location'])} · {safe(r['Dataset Region'])}</p><p>₹{r['Minimum Fee (INR)']:,.0f} minimum entry fee &nbsp; • &nbsp; {r['Average Duration (Hours)']:.2f} hrs average visit</p><p>{safe(r['Best Season'])}</p><p>{safe(r['Highlights'])}</p></div>''',unsafe_allow_html=True)
            with st.expander('More details'):
                for col in ['Cluster Name','Opening Timings','Transport / Distance','Entry Fee / Cost']:
                    st.write(f'**{col}:** {r[col]}')
        st.download_button('Download matching destinations',matches.to_csv(index=False),'destinations.csv','text/csv')
st.caption('Discover Maharashtra • Tourism Destination Clustering | Fees and durations are dataset estimates.')
