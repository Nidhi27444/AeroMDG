import random
import pandas as pd

DOMAINS={'Material':('part_id','description','supplier_id','category','status'), 'Supplier':('supplier_id','name','country','certification','status'), 'Customer':('customer_id','name','country','email','status')}
ROLES={'Viewer': {'read'}, 'Steward': {'read','resolve'}, 'Admin': {'read','resolve','manage'}}
def generate(seed=42):
    rng=random.Random(seed)
    countries=['DE','FR','US','GB','SG','DK']
    suppliers=pd.DataFrame([{'supplier_id':f'S{i:04}', 'name':f'Aero Supplier {i}', 'country':rng.choice(countries),'certification':rng.choice(['AS9100','ISO9001']), 'status':'Active'} for i in range(1,151)])
    customers=pd.DataFrame([{'customer_id':f'C{i:04}','name':f'Airline {i}', 'country':rng.choice(countries),'email':f'ops{i}@example.com','status':'Active'} for i in range(1,301)])
    materials=pd.DataFrame([{'part_id':f'P{i:05}','description':f'{rng.choice(["Valve","Sensor","Bearing","Filter","Seal"])} assembly {i}', 'supplier_id':f'S{rng.randint(1,150):04}', 'category':rng.choice(['Hydraulics','Avionics','Mechanical']), 'status':'Active'} for i in range(1,2501)])
    data={'Material':materials,'Supplier':suppliers,'Customer':customers}
    for domain,df in data.items():
        key=DOMAINS[domain][0]
        for idx in rng.sample(list(df.index),max(2,len(df)//35)): df.loc[idx,DOMAINS[domain][1]]=None
        for idx in rng.sample(list(df.index),max(2,len(df)//50)): df.loc[idx,'status']='Unknown'
        duplicate=df.iloc[:max(2,len(df)//100)].copy()
        data[domain]=pd.concat([df,duplicate],ignore_index=True)
    data['Material'].loc[0:15,'supplier_id']='S9999'
    data['Supplier'].loc[0:4,'country']='XX'
    data['Customer'].loc[0:9,'email']='invalid'
    return data

def validate(data):
    rows=[]; metrics=[]
    for domain,df in data.items():
        key=DOMAINS[domain][0]
        checks={}
        checks['Completeness']=df[list(DOMAINS[domain])].isna().any(axis=1)|df[list(DOMAINS[domain])].fillna('').astype(str).apply(lambda c:c.str.strip().eq('')).any(axis=1)
        checks['Uniqueness']=df[key].duplicated(keep=False)
        checks['Validity']=~df.status.isin(['Active','Inactive'])
        if domain=='Material':
            checks['Consistency']=~df.supplier_id.isin(data['Supplier'].supplier_id)
        else:
            checks['Consistency']=~df.country.isin(['DE','FR','US','GB','SG','DK'])
        if domain=='Customer': checks['Validity'] |= ~df.email.fillna('').str.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+')
        if domain=='Supplier': checks['Validity'] |= ~df.certification.isin(['AS9100','ISO9001'])
        for rule,mask in checks.items():
            metrics.append({'domain':domain,'dimension':rule,'passed':int((~mask).sum()),'total':len(df),'score':round(100*(~mask).mean(),2)})
            for i in df.index[mask]:
                rows.append({'issue_id':f'{domain}-{i}-{rule}','domain':domain,'record_id':df.loc[i,key],'row':int(i),'rule':rule,'severity':'High' if rule in ['Consistency','Uniqueness'] else 'Medium','action':{'Completeness':'Populate required fields from verified source','Uniqueness':'Review duplicate records before merging','Validity':'Correct value using approved reference data','Consistency':'Verify reference and correct mapping'}[rule]})
    return pd.DataFrame(metrics),pd.DataFrame(rows,columns=['issue_id','domain','record_id','row','rule','severity','action'])

def quality_score(metrics):
    return 100*metrics.passed.sum()/metrics.total.sum() if metrics.total.sum() else 0

def allowed(role,action): return action in ROLES.get(role,set())
