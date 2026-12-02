from pathlib import Path
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA


def train_model():
    df = pd.read_csv(Path(__file__).parent / 'Maharashtra_Tourist_Places.csv')
    df = df.drop_duplicates(subset='Place Name', keep='last').reset_index(drop=True)
    mask = (df['Ideal Duration'] == '45 mins - 1 Hour') & (df['Duration Min (Hours)'] == 45)
    df.loc[mask, 'Duration Min (Hours)'] = 0.75
    df['Average Duration (Hours)'] = (df['Duration Min (Hours)'] + df['Duration Max (Hours)']) / 2
    numerical = ['Minimum Fee (INR)', 'Average Duration (Hours)']
    categorical = ['Broad Category', 'Season Group']
    X = df[numerical + categorical].copy()
    X[numerical] = X[numerical].fillna(X[numerical].median())
    X[categorical] = X[categorical].fillna('Unknown')
    scaled = pd.DataFrame(StandardScaler().fit_transform(X[numerical]), columns=numerical, index=X.index)
    X_scaled = pd.concat([scaled, pd.get_dummies(X[categorical], dtype=int)], axis=1)
    labels = {'K-Means': KMeans(n_clusters=3, random_state=42, n_init=10).fit_predict(X_scaled),
              'Hierarchical': AgglomerativeClustering(n_clusters=3, linkage='ward').fit_predict(X_scaled)}
    scores = {name: silhouette_score(X_scaled, lab) for name, lab in labels.items()}
    best = max(scores, key=scores.get)
    df['Cluster'] = labels[best]
    profile = df.groupby('Cluster').agg(Total_Destinations=('Place Name','size'), Average_Fee=('Minimum Fee (INR)','mean'), Average_Duration=('Average Duration (Hours)','mean'), Dominant_Category=('Broad Category',lambda x: x.mode().iloc[0] if not x.mode().empty else 'Unknown'), Dominant_Season=('Season Group',lambda x: x.mode().iloc[0] if not x.mode().empty else 'Unknown'))
    premium = profile.Average_Fee.idxmax()
    remaining = profile.drop(premium)
    extended = remaining.Average_Duration.idxmax()
    budget = remaining.drop(extended).index[0]
    names = {budget:'Budget-Friendly & Short-Visit', premium:'Premium Paid', extended:'Extended-Visit'}
    df['Cluster Name'] = df.Cluster.map(names)
    profile.index = profile.index.map(names)
    profile.index.name = 'Tourism Segment'
    df[['PC1','PC2']] = PCA(n_components=2).fit_transform(X_scaled)
    return df, profile, scores, best
