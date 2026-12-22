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
                           ('thicknessRatio', .06, .24),
                           ('quarterChordSweepDeg', -45, 45)]:
        value = raw.get(key, .12 if key == 'thicknessRatio' else 0.0 if key == 'quarterChordSweepDeg' else None)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(key + ' must be a number.')
        if math.isnan(value) or math.isinf(value) or not low <= value <= high:
            raise ValueError(key + ' is outside the supported range.')
        values[key] = float(value)
    # NX geometry needs a larger absolute scale than the analytical beam model.
    kink = raw.get('trailingEdgeKinkSpanM', 0.0)
    if isinstance(kink, bool) or not isinstance(kink, (int, float)) or not math.isfinite(kink):
        raise ValueError('trailingEdgeKinkSpanM must be finite.')
    if kink != 0 and not .05 <= kink <= values['semiSpanM']-.05:
        raise ValueError('Kink must be at least 0.05 m from root and tip, or zero to disable.')
    values['trailingEdgeKinkSpanM'] = float(kink)
    planform_sections(values)
    if min(values['rootChordM'], values['tipChordM']) < .01:
        raise ValueError('NX adapter requires chords of at least 0.01 m.')
    enabled = raw.get('structureEnabled', False)
    if not isinstance(enabled, bool):
        raise ValueError('structureEnabled must be a boolean.')
    values['structureEnabled'] = enabled
    for key, default in [('frontSparRatio', .20), ('rearSparRatio', .65), ('ribSpacingM', .5),
                         ('sparThicknessM', .005), ('ribThicknessM', .005)]:
        value = raw.get(key, default)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(key + ' must be a finite number.')
        values[key] = float(value)
    validate_structure(values)
    return values


def validate_structure(p):
    if not .05 <= p['frontSparRatio'] < p['rearSparRatio'] <= .95 or p['rearSparRatio'] - p['frontSparRatio'] < .05 - 1e-12:
        raise ValueError('Spars must lie between 5% and 95% chord, at least 5% chord apart.')
    if not .05 <= p['ribSpacingM'] <= 5:
        raise ValueError('Maximum rib pitch must be 0.05..5 m.')
    if not all(.001 <= p[k] <= .05 for k in ['sparThicknessM', 'ribThicknessM']):
        raise ValueError('Wall thicknesses must be 0.001..0.05 m.')
    if not p['structureEnabled']:
        return
    bays = int(math.ceil(p['semiSpanM'] / p['ribSpacingM']))
    if bays > 100:
        raise ValueError('At most 201 ribs are supported. Choose a larger rib pitch.')
    if p['sparThicknessM'] > .02 * min(s[1] for s in planform_sections(p)):
        raise ValueError('Spar wall exceeds 2% of the smallest chord.')
    if p['ribThicknessM'] > .1 * min(p['semiSpanM'] / bays, p['semiSpanM']):
        raise ValueError('Rib thickness exceeds 10% of the actual rib pitch.')


def rib_stations(p):
    """Nominal stations include both tips and one central/root rib."""
    bays = int(math.ceil(p['semiSpanM'] / p['ribSpacingM']))
    return [i * (p['semiSpanM'] / bays) for i in range(-bays, bays + 1)]


def planform_sections(p):
    """(span, chord, aft LE offset). Kink uses straight LE and unswept inner TE.

    quarterChordSweepDeg then specifies the OUTER panel quarter-chord sweep.
    """
    root, tip, length = p['rootChordM'], p['tipChordM'], p['semiSpanM']
    sweep = p.get('quarterChordSweepDeg', 0.0)
    kink = p.get('trailingEdgeKinkSpanM', 0.0)
    if not kink:
        return [(0.0, root, 0.0), (length, tip, leading_edge_offset(root, tip, length, sweep))]
    le_slope = ((length-kink)*math.tan(math.radians(sweep))+.25*(root-tip))/(length-.75*kink)
    kink_chord = root-kink*le_slope
    if kink_chord < .01:
        raise ValueError('Kink chord must be at least 0.01 m; adjust kink position or sweep.')
    return [(0.0, root, 0.0), (kink, kink_chord, kink*le_slope), (length, tip, length*le_slope)]


def spar_sections(p, fraction, sign, panel_index=0):
    # X-width accounts for web sweep, so thickness normal to the web is prescribed.
    stations = planform_sections(p)[panel_index:panel_index+2]
    if len(stations) != 2:
        raise ValueError('Unknown spar panel.')
    a, b = stations
    slope = ((b[2]+fraction*b[1])-(a[2]+fraction*a[1]))/(b[0]-a[0])
    half_width = 500 * p['sparThicknessM'] * math.sqrt(1 + slope * slope)
    profiles = []
    for y, chord, offset in stations:
        y *= sign
        x = -1000 * (offset + fraction * chord)
        h = 1000 * chord * p['thicknessRatio']
        profiles.append([(x-half_width, 1000*y, -h), (x+half_width, 1000*y, -h),
                         (x+half_width, 1000*y, h), (x-half_width, 1000*y, h)])
    return profiles


def half_thickness(x, ratio):
    if x == 0 or x == 1:
        return 0.0
    return 5 * ratio * (.2969 * math.sqrt(x) - .1260 * x - .3516 * x*x
                        + .2843 * x*x*x - .1036 * x*x*x*x)


def leading_edge_offset(root_chord_m, chord_m, span_m=0.0, sweep_deg=0.0):
    """Aft offset; positive quarter-chord sweep moves tips toward -X."""
    return .25 * (root_chord_m - chord_m) + abs(span_m) * math.tan(math.radians(sweep_deg))


def section_points(chord_m, span_m, ratio, intervals=80, leading_edge_m=0.0):
    """+X: forward/flight, Y: span, Z: up; chord runs along -X; SI to mm."""
    upper = []
    for i in range(intervals + 1):
        x = (1 - math.cos(math.pi * i / intervals)) / 2
        upper.append((-1000.0 * (leading_edge_m + chord_m * x), 1000.0 * span_m,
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


def create_half(part, span_m, root_m, tip_m, ratio, name, nx, sweep_deg=0.0, kink_span_m=0.0):
    import NXOpen.Features
    p = {'rootChordM': root_m, 'tipChordM': tip_m, 'semiSpanM': abs(span_m),
         'quarterChordSweepDeg': sweep_deg, 'trailingEdgeKinkSpanM': kink_span_m}
    stations = planform_sections(p)
    panels = []
    for index in range(len(stations)-1):
        profiles = []
        for span, chord, offset in stations[index:index+2]:
            upper, lower = section_points(chord, math.copysign(span, span_m), ratio, leading_edge_m=offset)
            pair = [create_spline(part, upper, nx), create_spline(part, lower, nx)]
            profiles.append((pair, upper[20]))
        panels.append(loft_curves(part, profiles, name+'_Panel_%d' % index, nx))
    body = panels[0]
    for panel in panels[1:]:
        body = boolean_body(part, body, panel, nx.Features.Feature.BooleanType.Unite, False, name, nx)
    body.SetName(name)
    return body


def loft_curves(part, profiles, name, nx):
    builder = part.Features.CreateThroughCurvesBuilder(nx.Features.Feature.Null)
    curves = []
    try:
        builder.BodyPreference = nx.Features.ThroughCurvesBuilder.BodyPreferenceTypes.Solid
        builder.PatchType = nx.Features.ThroughCurvesBuilder.PatchTypes.Multiple
        builder.Construction = nx.Features.ThroughCurvesBuilder.ConstructionMethod.Normal
        builder.PositionTolerance = .01
        for pair, help_point in profiles:
            curves.extend(pair)
            section = part.Sections.CreateSection(.01, .01, .5)
            section.SetAllowedEntityTypes(nx.Section.AllowTypes.OnlyCurves)
            section.AllowSelfIntersection(False)
            rule = part.ScRuleFactory.CreateRuleCurveDumb(pair)
            section.AddToSection([rule], pair[0], nx.NXObject.Null, nx.NXObject.Null,
                                 nx.Point3d(*help_point), nx.Section.Mode.Create, False)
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


def rectangle_curves(part, points, nx):
    return [part.Curves.CreateLine(nx.Point3d(*points[i]), nx.Point3d(*points[(i+1) % 4]))
            for i in range(4)]


def boolean_body(part, target, tool, operation, retain_tool, name, nx):
    builder = part.Features.CreateBooleanBuilderUsingCollector(nx.Features.BooleanFeature.Null)
    try:
        builder.Operation = operation
        builder.Targets.Add(target)
        rule = part.ScRuleFactory.CreateRuleBodyDumb([tool])
        collector = part.ScCollectors.CreateCollector()
        collector.ReplaceRules([rule], False)
        builder.ToolBodyCollector = collector
        builder.RetainTool = retain_tool
        builder.RetainTarget = False
        builder.Tolerance = .01
        feature = builder.CommitFeature()
        feature.SetName(name)
        bodies = [b for b in feature.GetBodies() if not retain_tool or b.Tag != tool.Tag]
        if len(bodies) != 1 or not bodies[0].IsSolidBody:
            raise RuntimeError(name + ': expected one connected solid body.')
        bodies[0].SetName(name)
        return bodies[0]
    finally:
        builder.Destroy()


def create_structure(part, halves, p, nx):
    import NXOpen.Features
    import NXOpen.Layer
    envelope = boolean_body(part, halves[0], halves[1], nx.Features.Feature.BooleanType.Unite,
                            False, 'Reference_Wing_Envelope', nx)
    envelope.Layer = 20
    components = []
    for sign, side in [(1, 'Right'), (-1, 'Left')]:
        for fraction, label in [(p['frontSparRatio'], 'Front'), (p['rearSparRatio'], 'Rear')]:
            name = 'Spar_' + label + '_' + side
            panels = []
            for index in range(len(planform_sections(p))-1):
                profiles = spar_sections(p, fraction, sign, index)
                curves = [(rectangle_curves(part, coords, nx), coords[0]) for coords in profiles]
                panels.append(loft_curves(part, curves, name + '_Blank_%d' % index, nx))
            raw = panels[0]
            for panel in panels[1:]:
                raw = boolean_body(part, raw, panel, nx.Features.Feature.BooleanType.Unite, False, name+'_Blank', nx)
            body = boolean_body(part, raw, envelope, nx.Features.Feature.BooleanType.Intersect,
                                True, name, nx)
            body.Color, body.Layer = 186, 10
            body.RedisplayObject()
            components.append((body, name, None))
    stations = planform_sections(p)
    max_chord = 1000 * max(s[1] for s in stations)
    min_x = -1000*max(s[2]+s[1] for s in stations)
    max_x = -1000*min(s[2] for s in stations)
    height = max_chord * p['thicknessRatio']
    t = 1000 * p['ribThicknessM']
    for i, station in enumerate(rib_stations(p)):
        # Terminal ribs are shifted inboard by half their thickness to stay full thickness.
        center = max(-1000*p['semiSpanM']+t/2, min(1000*station, 1000*p['semiSpanM']-t/2))
        builder = part.Features.CreateBlockFeatureBuilder(nx.Features.Feature.Null)
        try:
            builder.SetOriginAndLengths(nx.Point3d(min_x-1.0, center-t/2, -height),
                                        str(max_x-min_x+2), str(t), str(2*height))
            raw = builder.CommitFeature().GetBodies()[0]
        finally:
            builder.Destroy()
        name = 'Rib_%02d' % i
        body = boolean_body(part, raw, envelope, nx.Features.Feature.BooleanType.Intersect,
                            True, name, nx)
        body.Color, body.Layer = 36, 11
        body.RedisplayObject()
        components.append((body, name, station))
    envelope.Blank()
    part.Layers.SetState(10, nx.Layer.State.Selectable)
    part.Layers.SetState(11, nx.Layer.State.Selectable)
    for body, name, station in components:
        body.Unblank()
    return envelope, components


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
                              p['tipChordM'], p['thicknessRatio'], name, nx, p['quarterChordSweepDeg'], p['trailingEdgeKinkSpanM'])
                  for sign, name in [(1, 'Airframe_Right'), (-1, 'Airframe_Left')]]
        uf = nx.UF.UFSession.GetUFSession()
        boxes = [list(uf.ModlGeneral.AskBoundingBox(body.Tag)) for body in bodies]
        # Bounding boxes must contain the requested nominal span and chord.
        full_span_mm = max(b[4] for b in boxes) - min(b[1] for b in boxes)
        chord_mm = max(b[3] for b in boxes) - min(b[0] for b in boxes)
        expected_span = 2000 * p['semiSpanM']
        stations = planform_sections(p)
        tip_offset_mm = 1000*stations[-1][2]
        expected_chord = 1000*(max(s[2]+s[1] for s in stations)-min(s[2] for s in stations))
        if abs(full_span_mm - expected_span) > max(.1, expected_span * .001):
            raise RuntimeError('NX bounding-box span does not match the project.')
        if abs(chord_mm - expected_chord) > max(.1, expected_chord * .001):
            raise RuntimeError('NX bounding-box chord does not match the project.')
        component_report = []
        if p['structureEnabled']:
            envelope, components = create_structure(part, bodies, p, nx)
            for body, name, station in components:
                box = list(uf.ModlGeneral.AskBoundingBox(body.Tag))
                if not body.IsSolidBody or any(box[i+3] - box[i] <= 0 for i in range(3)):
                    raise RuntimeError(name + ': invalid solid extents.')
                if box[1] < -1000*p['semiSpanM']-.1 or box[4] > 1000*p['semiSpanM']+.1:
                    raise RuntimeError(name + ': component extends beyond wing tips.')
                if station is not None and abs(box[4]-box[1]-1000*p['ribThicknessM']) > .1:
                    raise RuntimeError(name + ': rib thickness is incorrect.')
                component_report.append({'name': name, 'nominalStationM': station, 'boundingBoxMm': box})
            if len(list(part.Bodies)) != len(components) + 1:
                raise RuntimeError('Unexpected construction or missing bodies in completed structure.')
        part.ModelingViews.WorkView.Orient(nx.View.Canned.Isometric, nx.View.ScaleAdjustment.Fit)
        part.ModelingViews.WorkView.Fit()
        status = part.Save(nx.BasePart.SaveComponents.TrueValue, nx.BasePart.CloseAfterSave.FalseValue)
        status.Dispose()
        report = {'partPath': output, 'partUnits': 'mm', 'solidBodies': len(list(part.Bodies)),
                  'parametersSI': p, 'fullSpanMm': full_span_mm,
                  'maxChordMm': 1000*max(s[1] for s in stations), 'chordwiseExtentMm': chord_mm,
                  'boundingBoxesMm': boxes, 'profile': 'NACA00 closed trailing edge',
                  'structureComponents': component_report,
                  'sparWebCount': 4 if p['structureEnabled'] else 0,
                  'ribCount': len(rib_stations(p)) if p['structureEnabled'] else 0,
                  'referenceBodies': 1 if p['structureEnabled'] else 2,
                  'quarterChordSweepDeg': p['quarterChordSweepDeg'],
                  'sweepReference': 'outer panel quarter chord' if p['trailingEdgeKinkSpanM'] else 'quarter chord',
                  'planformSections': [{'spanM': s[0], 'chordM': s[1], 'leadingEdgeXMm': -1000*s[2],
                                        'trailingEdgeXMm': -1000*(s[2]+s[1]),
                                        'quarterChordXMm': -1000*(s[2]+.25*s[1])} for s in stations],
                  'rootQuarterChordXMm': -250*p['rootChordM'],
                  'tipQuarterChordXMm': -tip_offset_mm-250*p['tipChordM'],
                  'tipLeadingEdgeOffsetMm': -tip_offset_mm,
                  'flightDirection': '+X',
                  'notes': 'Separate solid webs and full-profile ribs; overlapping joints; hidden reference envelope. No skin, flanges, mass or stiffness extraction.'
                           if p['structureEnabled'] else 'Two separate solid half-wings; no structure.'}
        with open(output + '.json', 'w') as stream:
            json.dump(report, stream, indent=2)
        listing.WriteLine('AIRFRAME: model created and saved. Spar webs: %s; ribs: %s.' % (report['sparWebCount'], report['ribCount']))
        listing.WriteLine('Full span: %.3f mm; max chord: %.3f mm; quarter-chord sweep: %.3f deg' % (full_span_mm, report['maxChordMm'], p['quarterChordSweepDeg']))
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
