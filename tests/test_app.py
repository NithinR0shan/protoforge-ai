from app import create_app, db


def test_project_creation_and_analysis():
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    client = app.test_client()
    response = client.post('/api/projects', json={'idea':'Create a smart irrigation system using soil moisture sensors'})
    assert response.status_code == 200
    project_id = response.get_json()['project_id']
    result = client.post(f'/api/projects/{project_id}/analyse', json={})
    assert result.status_code == 200
    assert len(result.get_json()['results']) > 0
