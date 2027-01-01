"""Verify live Java geometry against the NX journal's independently computed sections."""
import json
import math
import os
import sys
import urllib.request

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'nx'))
from airframe_nx import parameters_from_project, planform_sections

base_url = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8080'
for filename in ['airframe-project.json', 'airframe-swept-project.json', 'airframe-kink-project.json']:
    with open(os.path.join(root, 'nx', filename), encoding='utf-8-sig') as stream:
        project = json.load(stream)
    expected = planform_sections(parameters_from_project(project))
    request = urllib.request.Request(base_url+'/api/analyze',
        data=json.dumps(project['parameters']).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=15) as response:
        actual = json.load(response)['geometry']
    sections = actual['planformSections']
    if len(sections) != len(expected):
        raise AssertionError(filename+': different panel count')
    for got, want in zip(sections, expected):
        for field, value in zip(['spanM', 'chordM', 'leadingEdgeAftM'], want):
            if not math.isclose(got[field], value, rel_tol=1e-11, abs_tol=1e-11):
                raise AssertionError('{}: {} differs (Java {}, NX {})'.format(filename, field, got[field], value))
    area = sum((b[0]-a[0])*(a[1]+b[1]) for a, b in zip(expected, expected[1:]))
    if not math.isclose(actual['areaM2'], area, rel_tol=1e-11):
        raise AssertionError(filename+': different planform area')
    print(filename+': Java/NX section coordinates and area match')
