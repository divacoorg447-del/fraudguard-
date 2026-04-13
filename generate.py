import pandas as pd
import numpy as np
import random

random.seed(42)
np.random.seed(42)

schemes = ['MGNREGS', 'PM-KISAN', 'Ayushman Bharat', 'PMAY', 'Mid-Day Meal', 'PMEGP']
states = ['Bihar', 'UP', 'Jharkhand', 'Rajasthan', 'MP', 'Maharashtra']

shared_phones = [f'98{random.randint(10000000,99999999)}' for _ in range(20)]

rows = []
for i in range(500):
    is_fraud = random.random() < 0.15
    rows.append({
        'beneficiary_id': f'BEN{i:04d}',
        'name': f'Person_{i}',
        'phone': random.choice(shared_phones) if is_fraud else f'7{random.randint(100000000,999999999)}',
        'state': random.choice(states),
        'scheme': random.choice(schemes),
        'claims_per_month': random.randint(8,20) if is_fraud else random.randint(1,4),
        'amount': random.randint(50000,200000) if is_fraud else random.randint(5000,30000),
        'location_cluster': random.randint(1,3) if is_fraud else random.randint(1,10),
        'account_age_days': random.randint(1,30) if is_fraud else random.randint(100,1000),
        'is_fraud': 1 if is_fraud else 0
    })

df = pd.DataFrame(rows)
df.to_csv('data/beneficiaries.csv', index=False)
print(f"Done! Generated {len(df)} records, {df['is_fraud'].sum()} fraud cases")