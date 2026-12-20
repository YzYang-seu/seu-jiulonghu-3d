"""Parked bicycles at both edges of the forecourt. Preview collection only."""
from math import sin, cos, pi
import random
from jlh_parts import Part, centers
from portico import material as m
from campus.palette import rgb


def city_bike(step_through):
    p = Part()
    frame = "cycle_frame"
    wire = "cycle_wire"
    tyre = "cycle_tyre"
    for x in (-.502, .548):
        hub = (x, 0., .334)
        p.ring(tyre, hub, (0, 1, 0), .311, .023, 36, 7)
        p.ring(wire, hub, (0, 1, 0), .283, .011, 36)
        p.column(wire, (x, -.078, .334), (x, .078, .334), .029, 12)
        for i in range(18):
            t = 2*pi*i/18
            p.column(wire, (x, -.033 if i%2 else .033, .334),
                     (x+.283*cos(t), 0, .334+.283*sin(t)), .0016, 4)
        for i in range(10):
            def rim(j):
                a = .52+j*.245
                return x+.354*cos(a), 0, .334+.354*sin(a)
            p.column(frame, rim(i), rim(i+1), .022, 6)
    crank = (-.06, 0., .293)
    seat = (-.191, 0., .776)
    headset = (.357, 0., .74)
    for side in (-1, 1):
        rear = (-.502, .056*side, .334)
        p.column(frame, rear, seat, .013)
        p.column(frame, rear, crank, .014)
        p.column(frame, (.548, .046*side, .334), (.417, .034*side, .601), .015)
        p.column(frame, (.417, .034*side, .601), headset, .017)
        p.column(wire, rear, (-.628, side*.063, .729), .006, 6)
        p.column(wire, rear, (-.359, side*.063, .729), .006, 6)
        p.column(wire, (-.694, side*.063, .727), (-.206, side*.063, .743), .011, 8)
        pedal = (-.06+.075*side, .106*side, .293+.137*side)
        p.column(wire, (-.06, .099*side, .293), pedal, .015, 8)
        p.box(tyre, pedal[0]-.041, pedal[0]+.041, min(side*.09, side*.194),
              max(side*.09, side*.194), pedal[2]-.019, pedal[2]+.019)
    p.ring(wire, (-.06, -.084, .293), (0, 1, 0), .097, .012, 22)
    for side in (-1, 1):
        p.column(tyre, (-.06, -.084, .293+side*.097), (-.502, -.067, .334+side*.04), .006, 5)
    p.column(wire, (-.06, -.112, .293), (-.06, .112, .293), .034)
    p.column(frame, crank, seat, .024)
    p.column(frame, crank, (.407, 0., .644), .027)
    p.column(frame, (-.086, 0., .432) if step_through else seat, headset, .022)
    p.column(wire, seat, (-.221, 0., .909), .017)
    p.box(tyre, -.303, -.093, -.071, .071, .898, .957, .023)
    p.box(tyre, -.128, -.043, -.033, .033, .924, .96, .014)
    p.column(frame, (.408, 0., .64), (.296, 0., .888), .029)
    p.column(wire, (.296, 0., .888), (.265, 0., 1.044), .018)
    for side in (-1, 1):
        p.column(wire, (.265, 0., 1.043), (.276, side*.171, 1.092), .014)
        p.column(tyre, (.276, side*.171, 1.092), (.183, side*.284, 1.092), .018)
        p.column(wire, (.268, side*.172, 1.084), (.232, side*.246, 1.034), .006)
    if step_through:
        # Open wire basket, including the handlebar bracket and bottom supports.
        for z in (.739, .758, .958, .985):
            for side in (-1, 1):
                p.column(wire, (.38, side*.182, z), (.696, side*.182, z), .006, 5)
            for x in (.38, .696):
                p.column(wire, (x, -.182, z), (x, .182, z), .006, 5)
        for y in centers(-.18, .18, 11):
            for x in (.38, .696):
                p.column(wire, (x, y, .739), (x, y, .985), .003, 4)
        for side in (-1, 1):
            p.column(wire, (.31, 0, .886), (.38, side*.141, .96), .007)
            p.column(wire, (.548, side*.054, .334), (.63, side*.077, .739), .006, 6)
            for x in centers(.38, .696, 8):
                p.column(wire, (x, side*.182, .739), (x, side*.182, .985), .003, 4)
    p.column("cycle_red", (-.68, 0., .72), (-.702, 0., .72), .042, 10)
    p.column(tyre, (-.18, -.027, .283), (-.267, -.166, .003), .008, 6)
    return p


def parking(kit, group):
    for key, colour, metal in [("tyre", "24232a", .03), ("wire", "b8bab6", .86),
                               ("red", "b32a14", .16), ("frame", "243448", .46),
                               ("blue", "168eb9", .42), ("lime", "b7cb4a", .48),
                               ("ivory", "d8d7cb", .45), ("black", "222328", .39),
                               ("orange", "de6b28", .58)]:
        m.shade("验收 · 单车 "+key, "cycle_"+key, rgb(colour), .36, metal)
    rng = random.Random(7221)
    bay = Part()
    for sign in (-1, 1):
        y = 15.24+sign*6.22
        for a in (-.977, .977):
            bay.box("line", -.79, 11.4, y+a-.021, y+a+.021, -.003, .001)
        for x in (-.79, 11.4):
            bay.box("line", x-.021, x+.021, y-.98, y+.98, -.003, .001)
        for j, x in enumerate(centers(-.76, 11.38, 15)):
            if (j in (3, 10, 11) and sign < 0) or (j in (4, 8) and sign > 0):
                continue
            step = rng.random() < .69
            obj = kit.place(group, "验收 · 带篮车" if step else "验收 · 通勤车",
                            lambda: city_bike(step), (x+rng.uniform(-.051, .051),
                            y+rng.uniform(-.19, .24), -.003),
                            pi/2*sign*rng.choice([1, 1, -1])+rng.uniform(-.22, .22))
            colour = rng.choice(["frame", "black", "blue", "black", "orange", "ivory", "lime"])
            for slot in obj.material_slots:
                if slot.material == kit.palette["cycle_frame"]:
                    slot.link = "OBJECT"
                    slot.material = kit.palette["cycle_"+colour]
            size = rng.uniform(.879, 1.032)
            obj.scale = (size, size, size)
    kit.place(group, "验收 · 非机动车泊位", bay)
