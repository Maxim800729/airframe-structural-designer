"""Airframe NX Open journal. Compatible with NX 12's Python 3.6.

Play this file inside NX. Place airframe-project.json beside this journal,
or pass its absolute path as the first journal argument. No external packages.
"""
from __future__ import print_function
import json
import math
import os
import sys
import uuid
import traceback


def parameters_from_project(project):
    if not isinstance(project, dict):
        raise ValueError('Project must be a JSON object.')
    if (project.get('type') != 'airframe-project' or type(project.get('schemaVersion')) is not int or
            project.get('schemaVersion') != 1 or project.get('units') != 'SI'):
        raise ValueError('Expected an Airframe schema 1 project with SI units.')
    raw = project.get('parameters')
    if not isinstance(raw, dict):
        raise ValueError('Project parameters must be an object.')
    values = {}
    for key, low, high in [('semiSpanM', .001, 10000),
                           ('rootChordM', .001, 1000),
                           ('tipChordM', .001, 1000),
                           ('thicknessRatio', .06, .24)]:
        value = raw.get(key, .12 if key == 'thicknessRatio' else None)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(key + ' must be a number.')
        if math.isnan(value) or math.isinf(value) or not low <= value <= high:
            raise ValueError(key + ' is outside the supported range.')
        values[key] = float(value)
    # NX geometry needs a larger absolute scale than the analytical beam model.
    if min(values['rootChordM'], values['tipChordM']) < .01:
        raise ValueError('NX adapter requires chords of at least 0.01 m.')
    return values


def half_thickness(x, ratio):
    if x == 0 or x == 1:
        return 0.0
    return 5 * ratio * (.2969 * math.sqrt(x) - .1260 * x - .3516 * x*x
                        + .2843 * x*x*x - .1036 * x*x*x*x)


def section_points(chord_m, span_m, ratio, intervals=80):
    """X: chord aft, Y: span right, Z: up; convert SI metres to mm."""
    upper = []
    for i in range(intervals + 1):
        x = (1 - math.cos(math.pi * i / intervals)) / 2
        upper.append((1000.0 * chord_m * x, 1000.0 * span_m,
                      1000.0 * chord_m * half_thickness(x, ratio)))
    lower = [(x, y, -z) for x, y, z in reversed(upper)]
    return upper, lower


def create_spline(part, coordinates, nx):
    import NXOpen.Features
    builder = part.Features.CreateStudioSplineBuilderEx(nx.NXObject.Null)
    try:
        builder.Type = nx.Features.StudioSplineBuilderEx.Types.ThroughPoints
        builder.Degree = 3
        builder.IsAssociative = False
        for xyz in coordinates:
            point = part.Points.CreatePoint(nx.Point3d(*xyz))
            point.Blank()
            constraint = builder.ConstraintManager.CreateGeometricConstraintData()
            constraint.Point = point
            builder.ConstraintManager.Append(constraint)
        builder.Commit()
        return builder.Curve
    finally:
        builder.Destroy()


def create_half(part, span_m, root_m, tip_m, ratio, name, nx):
    import NXOpen.Features
    builder = part.Features.CreateThroughCurvesBuilder(nx.Features.Feature.Null)
    curves = []
    try:
        builder.BodyPreference = nx.Features.ThroughCurvesBuilder.BodyPreferenceTypes.Solid
        builder.PatchType = nx.Features.ThroughCurvesBuilder.PatchTypes.Multiple
        builder.Construction = nx.Features.ThroughCurvesBuilder.ConstructionMethod.Normal
        builder.PositionTolerance = .01
        for span, chord in [(0, root_m), (span_m, tip_m)]:
            upper, lower = section_points(chord, span, ratio)
            pair = [create_spline(part, upper, nx), create_spline(part, lower, nx)]
            curves.extend(pair)
            section = part.Sections.CreateSection(.01, .01, .5)
            section.SetAllowedEntityTypes(nx.Section.AllowTypes.OnlyCurves)
            section.AllowSelfIntersection(False)
            rule = part.ScRuleFactory.CreateRuleCurveDumb(pair)
            section.AddToSection([rule], pair[0], nx.NXObject.Null, nx.NXObject.Null,
                                 nx.Point3d(*upper[20]), nx.Section.Mode.Create, False)
            builder.SectionsList.Append(section)
        feature = builder.CommitFeature()
        feature.SetName(name)
        bodies = feature.GetBodies()
        if len(bodies) != 1 or not bodies[0].IsSolidBody:
            raise RuntimeError(name + ': NX did not create exactly one solid body.')
        bodies[0].SetName(name)
        bodies[0].Color = 109
        for curve in curves:
            curve.Blank()
        return bodies[0]
    finally:
        builder.Destroy()


def build(project_path):
    import NXOpen
    import NXOpen.UF
    nx = NXOpen
    if os.path.getsize(project_path) > 128 * 1024:
        raise ValueError('Project JSON must be smaller than 128 KB.')
    with open(project_path, 'r', encoding='utf-8-sig') as stream:
        project = json.load(stream)
    p = parameters_from_project(project)
    session = nx.Session.GetSession()
    listing = session.ListingWindow
    listing.Open()
    output_dir = os.path.join(os.path.dirname(os.path.abspath(project_path)), 'generated')
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir)
    output = os.path.join(output_dir, 'airframe_wing_' + uuid.uuid4().hex[:12] + '.prt')
    part = session.Parts.NewDisplay(output, nx.Part.Units.Millimeters)
    mark = session.SetUndoMark(nx.Session.MarkVisibility.Visible, 'Build Airframe wing')
    try:
        bodies = [create_half(part, sign * p['semiSpanM'], p['rootChordM'],
                              p['tipChordM'], p['thicknessRatio'], name, nx)
                  for sign, name in [(1, 'Airframe_Right'), (-1, 'Airframe_Left')]]
        uf = nx.UF.UFSession.GetUFSession()
        boxes = [list(uf.ModlGeneral.AskBoundingBox(body.Tag)) for body in bodies]
        # Bounding boxes must contain the requested nominal span and chord.
        full_span_mm = max(b[4] for b in boxes) - min(b[1] for b in boxes)
        chord_mm = max(b[3] for b in boxes) - min(b[0] for b in boxes)
        expected_span = 2000 * p['semiSpanM']
        expected_chord = 1000 * max(p['rootChordM'], p['tipChordM'])
        if abs(full_span_mm - expected_span) > max(.1, expected_span * .001):
            raise RuntimeError('NX bounding-box span does not match the project.')
        if abs(chord_mm - expected_chord) > max(.1, expected_chord * .001):
            raise RuntimeError('NX bounding-box chord does not match the project.')
        part.ModelingViews.WorkView.Orient(nx.View.Canned.Isometric, nx.View.ScaleAdjustment.Fit)
        part.ModelingViews.WorkView.Fit()
        status = part.Save(nx.BasePart.SaveComponents.TrueValue, nx.BasePart.CloseAfterSave.FalseValue)
        status.Dispose()
        report = {'partPath': output, 'partUnits': 'mm', 'solidBodies': len(bodies),
                  'parametersSI': p, 'fullSpanMm': full_span_mm, 'maxChordMm': chord_mm,
                  'boundingBoxesMm': boxes, 'profile': 'NACA00 closed trailing edge',
                  'notes': 'Two separate solid half-wings; no internal structure or stiffness extraction.'}
        with open(output + '.json', 'w') as stream:
            json.dump(report, stream, indent=2)
        listing.WriteLine('AIRFRAME: created and saved two solid half-wings.')
        listing.WriteLine('Full span: %.3f mm; max chord: %.3f mm' % (full_span_mm, chord_mm))
        listing.WriteLine(output)
        return report
    except Exception:
        with open(os.path.join(output_dir, 'last_error.txt'), 'w') as stream:
            stream.write(traceback.format_exc())
        session.UndoToMark(mark, None)
        listing.WriteLine('AIRFRAME: build failed; geometry changes rolled back. No verified part was produced.')
        raise


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    # Interactive NX may retain unrelated application startup arguments.
    json_args = [arg for arg in sys.argv[1:] if arg.lower().endswith('.json')]
    project_path = json_args[0] if json_args else os.path.join(here, 'airframe-project.json')
    return build(os.path.abspath(project_path))


if __name__ == '__main__':
    main()
