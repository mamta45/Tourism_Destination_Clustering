import streamlit as st
import pandas as pd
import plotly.express as px
from model import train_model

st.set_page_config(page_title='Tourism Destination Explorer', page_icon='🗺️', layout='wide')

@st.cache_data
def load_model():
    return train_model()

df, profile, scores, best = load_model()
st.title('🗺️ Tourism Destination Explorer')
st.caption('Maharashtra | Unsupervised Machine Learning')
st.write('Explore tourist destinations grouped by entry fee, visit duration, category and season.')
a,b,c = st.columns(3)
a.metric('Destinations', len(df))
b.metric('Tourism segments', 3)
c.metric('Best model', best)
explore, analysis = st.tabs(['Explore destinations', 'Model analysis'])
with explore:
    segment = st.selectbox('Select tourism segment', ['Budget-Friendly & Short-Visit','Premium Paid','Extended-Visit'])
    group = df[df['Cluster Name'] == segment]
    p = profile.loc[segment]
    a,b,c = st.columns(3)
    a.metric('Destinations in segment', len(group))
    b.metric('Average minimum fee', f'₹{p.Average_Fee:,.2f}')
    c.metric('Average visit duration', f'{p.Average_Duration:.2f} hrs')
    a,b = st.columns(2)
    category = a.selectbox('Category', ['All'] + sorted(group['Broad Category'].dropna().unique().tolist()))
    season = b.selectbox('Season', ['All'] + sorted(group['Season Group'].dropna().unique().tolist()))
    if category != 'All': group = group[group['Broad Category'] == category]
    if season != 'All': group = group[group['Season Group'] == season]
    search = st.text_input('Search by place or location')
    if search.strip():
        group = group[group['Place Name'].str.contains(search.strip(), case=False, regex=False, na=False) | group['Location'].str.contains(search.strip(), case=False, regex=False, na=False)]
    cols = ['Place Name','Location','Broad Category','Minimum Fee (INR)','Average Duration (Hours)','Season Group']
    st.subheader(f'Matching destinations ({len(group)})')
    if group.empty:
        st.info('No destinations match these filters. Try changing your selection.')
    else:
        limit = st.selectbox('Number of results', [10,25,50,'All'])
        result = group[cols] if limit == 'All' else group[cols].head(limit)
        st.dataframe(result, hide_index=True, use_container_width=True)
        st.download_button('Download matching destinations (CSV)', group[cols].to_csv(index=False).encode('utf-8-sig'), 'destinations.csv', 'text/csv')
        place = st.selectbox('View destination details', result['Place Name'].tolist())
        row = group[group['Place Name'] == place].iloc[0]
        st.markdown(f'**{place}**')
        for col in ['Highlights','Opening Timings','Entry Fee / Cost','Transport / Distance','Suitable For']:
            st.write(f'**{col}:** {row[col] if pd.notna(row[col]) else "Not available"}')
    st.caption('Fees and timings are from the supplied dataset, not live travel information.')
with analysis:
    st.subheader('Model comparison')
    comparison = pd.DataFrame({'Model': list(scores), 'Silhouette Score': list(scores.values())})
    st.dataframe(comparison, hide_index=True, use_container_width=True)
    st.plotly_chart(px.bar(comparison, x='Model', y='Silhouette Score', text_auto='.4f'), use_container_width=True)
    st.write(f'**Selected model:** {best} — highest silhouette score.')
    st.subheader('Cluster profiles')
    st.dataframe(profile.round(2), use_container_width=True)
    counts = df['Cluster Name'].value_counts().rename_axis('Segment').reset_index(name='Destinations')
    st.plotly_chart(px.bar(counts, x='Segment', y='Destinations', color='Segment', text_auto=True), use_container_width=True)
    st.subheader('PCA cluster visualization')
    st.plotly_chart(px.scatter(df, x='PC1', y='PC2', color='Cluster Name', hover_name='Place Name'), use_container_width=True)
    st.caption('PCA reduces the model features to two dimensions for visualization only.')
    st.subheader('Feature distribution by cluster')
    feature = st.selectbox('Select feature', ['Broad Category','Season Group','Minimum Fee (INR)','Average Duration (Hours)'])
    for name, group in df.groupby('Cluster Name'):
        st.write(f'**{name} ({len(group)} destinations)**')
        if pd.api.types.is_numeric_dtype(group[feature]):
            values = pd.cut(group[feature], bins=5).value_counts(sort=False)
        else:
            values = group[feature].value_counts()
        chart = pd.DataFrame({'Value': values.index.astype(str), 'Destinations': values.values})
        st.plotly_chart(px.bar(chart, x='Value', y='Destinations', text_auto=True), use_container_width=True, key=name+feature)
