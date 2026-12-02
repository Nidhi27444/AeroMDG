from governance import generate,validate,quality_score,allowed

def test_data_and_findings():
    data=generate(); m,q=validate(data)
    assert sum(map(len,data.values()))==2980
    assert set(m.dimension)=={'Completeness','Uniqueness','Validity','Consistency'}
    assert 0<quality_score(m)<100
    assert not q.issue_id.duplicated().any()
    assert ((q.domain=='Material')&(q.rule=='Consistency')).sum()>=16

def test_permissions():
    assert not allowed('Viewer','resolve')
    assert allowed('Steward','resolve')
    assert not allowed('Steward','manage')
    assert allowed('Admin','manage')

def test_reproducibility():
    a,b=generate(),generate()
    assert all(a[k].equals(b[k]) for k in a)
