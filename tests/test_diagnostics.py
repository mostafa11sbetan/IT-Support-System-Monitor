import json
import pytest
from diagnostics import diagnose, snapshot
from reports import export_report


@pytest.mark.parametrize('key,area', [('cpu_percent','CPU'),('memory_percent','Memory'),('disk_percent','System disk')])
@pytest.mark.parametrize('value,level', [(80,'Warning'),(95,'High')])
def test_thresholds(key, area, value, level):
    assert any(f['area']==area and f['level']==level for f in diagnose({key:value}))


def test_normal():
    assert diagnose({'cpu_percent':20})[0]['level']=='Info'


def test_dns_failure():
    assert diagnose({}, {'dns':'fail','tcp':'pass'})[0]['area']=='DNS'


def test_tcp_failure():
    assert diagnose({}, {'dns':'pass','tcp':'fail'})[0]['area']=='Connectivity'


def test_no_interfaces():
    assert diagnose({'active_interfaces':0})[0]['area']=='Network'


def test_json_export(tmp_path):
    path=tmp_path/'report.json'
    export_report(path, {'cpu_percent':12}, None, diagnose({'cpu_percent':12}))
    assert json.loads(path.read_text())['metrics']['cpu_percent']==12


def test_html_escapes(tmp_path):
    path=tmp_path/'report.html'
    export_report(path, {'os':'<script>'}, None, [])
    assert '&lt;script&gt;' in path.read_text()
    assert '<script>' not in path.read_text()


def test_unsupported_extension(tmp_path):
    with pytest.raises(ValueError): export_report(tmp_path/'report.txt', {}, None, [])


def test_live_sample():
    result=snapshot()
    assert 0<=result['cpu_percent']<=100
    assert 0<=result['memory_percent']<=100
    assert 0<=result['disk_percent']<=100
    assert result['disk_free_gib']>=0
