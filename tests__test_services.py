from app.services import build_project, failure_analysis


def test_build_project_returns_components():
    project = build_project('Create a smart irrigation system using soil moisture sensors')
    assert project['title']
    assert len(project['components']) >= 4
    assert project['components'][0]['code'] == 'CMP-001'


def test_failure_analysis_returns_fmea_fields():
    results = failure_analysis([{'code':'CMP-1','name':'Water Pump'}])
    assert len(results) == 1
    assert results[0]['rpn'] == results[0]['severity'] * results[0]['occurrence'] * results[0]['detection']
    assert results[0]['risk'] in {'Low','Medium','High'}
