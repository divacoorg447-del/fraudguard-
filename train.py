import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
import networkx as nx

df = pd.read_csv('data/beneficiaries.csv')

le_state = LabelEncoder()
le_scheme = LabelEncoder()
df['state_enc'] = le_state.fit_transform(df['state'])
df['scheme_enc'] = le_scheme.fit_transform(df['scheme'])

features = ['claims_per_month', 'amount', 'location_cluster', 'account_age_days', 'state_enc', 'scheme_enc']
X = df[features]

model = IsolationForest(contamination=0.15, random_state=42)
df['anomaly_score'] = model.fit_predict(X)
df['fraud_score'] = model.decision_function(X)
df['fraud_score'] = 1 - (df['fraud_score'] - df['fraud_score'].min()) / (df['fraud_score'].max() - df['fraud_score'].min())
df['predicted_fraud'] = (df['anomaly_score'] == -1).astype(int)

G = nx.Graph()
phone_groups = df.groupby('phone')['beneficiary_id'].apply(list)
for phone, bens in phone_groups.items():
    if len(bens) > 1:
        for i in range(len(bens)):
            for j in range(i+1, len(bens)):
                G.add_edge(bens[i], bens[j])

df['network_connections'] = df['beneficiary_id'].apply(lambda x: G.degree(x) if x in G else 0)
df['final_fraud_flag'] = ((df['predicted_fraud'] == 1) | (df['network_connections'] > 2)).astype(int)

df.to_csv('data/scored.csv', index=False)
print(f"Done! Fraud cases detected: {df['final_fraud_flag'].sum()}")