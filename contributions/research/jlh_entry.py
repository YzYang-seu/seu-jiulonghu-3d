"""The two stair curtains, the east entrance and its freestanding directory."""
from math import atan2, cos, sin
from jlh_parts import Part, centers, offset, EAST, WEST
from jlh_facade import LEVELS, sash, grille, ac_unit
import jlh_roof as roof


def curtain(width, count, floor, top, floors, vents=(), material="curtain"):
    """A closed glass sheet per light. Top hung openers pivot at the upper rail."""
    p = Part()
    w, h = width/count, (top-floor)/floors
    for j in range(count+1):
        x = w*j
        p.box("frame", x-.047, x+.047, -.071, .127, floor-.06, top+.06)
        p.box("steel", x-.021, x+.021, -.084, -.069, floor-.06, top+.06)
    levels = [floor]
    for i in range(floors):
        levels.extend(floor+h*(i+t) for t in (.208, .636, .796, 1))
    for j in range(count):
        a, b = j*w+.047, (j+1)*w-.047
        for z in levels:
            p.box("frame", a, b, -.052, .121, z-.039, z+.039)
        for k, (u, v) in enumerate(zip(levels, levels[1:])):
            low, high = u+.039, v-.039
            if (j, k) in vents:
                angle = -.38
                mid = (low+high)*.5
                cy = (high-low)*.5*sin(angle)
                cz = high-(high-low)*.5*cos(angle)
                for x in (a+.019, b-.019):
                    p.box("frame", x-.019, x+.019, cy-.041, cy+.016,
                          cz-(high-low)/2, cz+(high-low)/2, rot=(angle, 0, 0))
                    p.column("inox", (x, .015, low), (x, cy*1.8, low+.103), .011, 6)
                for z in (low+.019, high-.019):
                    y0, z0 = cy-(z-mid)*sin(angle), cz+(z-mid)*cos(angle)
                    p.box("frame", a, b, y0-.041, y0+.016, z0-.019, z0+.019,
                          rot=(angle, 0, 0))
                p.box(material, a+.038, b-.038, cy-.006, cy+.006,
                      cz-(high-low)/2+.038, cz+(high-low)/2-.038, rot=(angle, 0, 0))
            else:
                p.box(material, a, b, -.013, -.001, low, high)
            if k%4 == 0 and material != "stair":
                p.box("frost", a, b, .127, .159, low, high)
    return p


def stairs(tower=True):
    """Paired flights with landings inside the two glazed stair enclosures."""
    p = Part()
    levels = LEVELS if tower else LEVELS[:-1]
    for z0, z1 in zip(levels, levels[1:]):
        rise = (z1-z0)/24
        p.box("stone", -8.64, -6., .37, 8.63, z0-.19, z0, .011)
        p.box("stone", -2.4, -.27, .37, 8.63, z0+12*rise-.19, z0+12*rise, .011)
        for j in range(2):
            a, b = (2.36, 4.36) if j == 0 else (4.65, 6.65)
            sign = 1 if not j else -1
            x0 = -6. if not j else -2.4
            foot = z0+12*j*rise
            for i in range(12):
                low = -6.+.3*(i if not j else 11-i)
                z = foot+(i+1)*rise
                p.box("stone", low, low+.30, a, b, z-.27, z, .005)
                p.box("reveal", low, low+.30, a+.035, b-.035, z-.395, z-.265)
            for y in (a+.05, b-.05):
                for i in (0, 3, 6, 9, 11):
                    x, z = x0+sign*(i+.5)*.30, foot+(i+1)*rise
                    p.column("steel", (x, y, z), (x, y, z+.903), .022, 8)
                p.column("inox", (x0, y, foot+.903+rise*.5),
                         (x0+sign*3.60, y, foot+.903+rise*12.5), .035)
        half = z0 + 12*rise
        # The fixture is surface mounted under the half-landing.
        p.box("white", -2.11, -1.74, 3.57, 5.43, half-.238, half-.19)
        p.box("tube", -2.07, -1.78, 3.6, 5.4, half-.285, half-.237)
        p.box("room", -2.39, -.3, .38, 1.32, half, half+.78)
        if tower:
            # Pale stringers and landing nosings read through the tower glazing.
            # Keep the outer stringer inside the width of each flight.
            angle = atan2(12*rise, 3.60)
            half_length = 1.8/cos(angle)
            for j, y in enumerate((2.418, 6.592)):
                mid = z0+(6+12*j)*rise-.173
                p.box("frost", -4.2-half_length, -4.2+half_length, y-.057, y+.057,
                      mid-.141, mid+.141, rot=(0, angle if j else -angle, 0))
            for x0, x1, height in [(-8.63, -6., z0), (-2.4, -.27, half)]:
                p.box("frost", x0, x1, .331, .37, height-.206, height)
        for y in (2.41, 6.6):
            p.column("inox", (-2.41, y, half+.903), (-1.33, y, half+.903), .035)
            p.column("steel", (-1.34, y, half), (-1.34, y, half+.905), .022)
    p.box("stone", -8.64, -6., .37, 8.63, levels[-1]-.19, levels[-1], .011)
    # Enclose the undercroft below the bottom flight.
    p.box("concrete", -8.64, -.32, .36, 8.64, -.22, -.04)
    return p


def tower(kit, group):
    p = Part()
    for m, z, top in [("plinth", -.27, LEVELS[1]), ("tile", LEVELS[1], 23.94)]:
        p.box(m, -9., 0., 0., .36, z, top)
        p.box(m, -9., 0., 8.64, 9., z, top)
        p.box(m, -9., -8.64, .36, 8.64, z, top)
        for a, b in ((.36, 2.22), (6.78, 8.64)):
            p.box(m, -.35, 0., a, b, z, top)
    for z, top in [(-.27, .31), (4.02, 4.56), (19.37, 20.30)]:
        p.box("plinth" if z < 5 else "tile", -.35, 0., 2.22, 6.78, z, top)
    for i in range(3):
        x = 2.22+1.52*i
        for j in range(10):
            u = x+.081+j*.147
            p.column("frame", (-.038, u, .32), (-.038, u, 4.02), .012, 6)
    kit.place(group, "角塔 · 承重墙与层间带", p)
    for name, z0, z1, floors in [("首层", .31, 4.02, 1), ("楼梯间", 4.56, 19.37, 4),
                                  ("设备层", 20.30, 23.94, 1)]:
        kit.place(group, "角塔 · "+name, curtain(4.56, 3, z0, z1, floors, material="stair"),
                  (-.121, 2.22, 0), EAST)
    # The flights run parallel to the east-facing glass. The stair in the
    # western return faces south and uses the unrotated version.
    kit.place(group, "角塔 · 折返梯与栏杆", stairs, (0., 9., 0.), EAST)
    lining = Part()
    lining.box("room", -7.16, -6.96, 2.71, 6.6, .15, 20.08)
    for z, top in zip(LEVELS, LEVELS[1:]):
        lining.box("room", -8.61, -.37, .36, .419, z+.006, top-.006)
        lining.box("room", -8.61, -.37, 8.592, 8.64, z+.006, top-.006)
        lining.box("tube", -3.46, -1.84, 1.27, 1.54, top-.268, top-.19)
    kit.place(group, "角塔 · 梯井内衬", lining)
    roof.lantern(kit, group)


def door_set():
    p = Part()
    for j in range(7):
        x = j*1.053
        p.box("frame", x-.038, x+.038, -.054, .064, .152, 3.51)
    for j in range(6):
        a = j*1.053+.038
        b = (j+1)*1.053-.038
        for z, top in [(.153, .282), (2.541, 2.642), (3.437, 3.515)]:
            p.box("frame", a, b, -.041, .062, z, top)
        p.box("clear", a, b, -.013, .002, .282, 2.541)
        p.box("clear", a, b, -.013, .002, 2.642, 3.437)
        p.box("teal", a, b, -.017, -.014, 1.26, 1.33)
        x = b-.126 if j%2 == 0 else a+.126
        p.column("inox", (x, -.171, .907), (x, -.171, 1.764), .021, 12)
        for z in (1.002, 1.657):
            p.column("inox", (x, -.17, z), (x, -.013, z), .016)
        p.box("steel", a+.034, a+.244, -.094, -.041, 2.543, 2.61)
    return p


def lobby(kit, group):
    # +u faces north. The glass bridge crosses the gap in the OSM shells.
    origin = (-3.11, 9., 0.)
    width = 12.46
    p = Part()
    for z in LEVELS[1:]:
        p.box("room", 0., width, .12, 16.86, z-.253, z)
    # Portico. The two central openings have no wall behind the entrance glass.
    p.box("stone", 0., width, -.28, 16.86, -.27, .15)
    p.box("plinth", 2.10, width, 16.54, 16.86, .15, .41)
    for j in range(2):
        p.box("stone", .02, width-.02, -.97+j*.348, -.622+j*.348,
              -.174, .05*(j+1), .012)
    p.box("plinth", 0., width, 0., 4.138, 3.585, 4.29)
    p.box("coping", -.024, width+.024, -.125, .19, 4.24, 4.365, .012)
    for x in (.29, 4.168, 8.292, 12.17):
        p.box("plinth", x-.29, x+.29, .034, .741, .15, 3.585, .014)
        p.box("stone", x-.316, x+.316, .004, .77, .15, .358, .01)
    for x in (2.189, 6.23, 10.286):
        for y in (1.28, 3.13):
            p.box("frame", x-.351, x+.351, y-.332, y+.332, 3.539, 3.589)
            p.box("tube", x-.304, x+.304, y-.284, y+.284, 3.527, 3.54)
    p.box("plinth", 0., 3.07, 4., 4.32, .15, 3.59)
    p.box("plinth", 9.39, width, 4., 4.32, .15, 3.59)
    p.box("frame", 3.07, 9.39, 4., 4.32, 3.511, 3.59)
    p.box("room", .28, width, 11.57, 11.76, .15, 4.1)
    for x in (1.63, 10.83):
        p.box("room", x-.987, x+.987, 7.15, 7.36, .15, 4.1)
    p.box("coping", 9.49, 12.21, 3.88, 4., 1.18, 2.706, .026)
    for i in range(2):
        for j in range(3):
            x, z = .67+j*.94, 1.87+i*.395
            p.box("louver", x-.453, x+.453, 3.935, 4., z, z+.37, .008)
            for u in (.114, .21):
                p.box("frame", x-.295, x+.295, 3.93, 3.935, z+u, z+u+.026)
    for x in (2.21, 10.16):
        p.column("white", (x, .86, 3.586), (x, .86, 3.529), .112, 20)
        p.column("dark", (x, .86, 3.529), (x, .86, 3.439), .084, 20, .047)
    for z, upper in zip(LEVELS, LEVELS[1:]):
        ceiling = upper-.253
        for i in range(3):
            x = 2.65+i*3.56
            p.box("tube", x-.617, x+.617, 6.4, 6.79, ceiling-.085, ceiling)
        if z > .2:
            p.box("room", .28, width, 6.98, 7.23, z, ceiling)
            for i, x in enumerate((1.95, 5.99, 10.15)):
                near = 1.48 if z > 16 else .41
                p.box("blind", x-.82, x+.82, near, near+.032,
                      z+.54+((i+int(z))%3)*.64, ceiling-.021)
    # Narrow mechanical screens and the edge returns on either side of the glass.
    for x in (0., width-.58):
        p.box("frame", x, x+.58, .25, .517, 4.32, 16.43)
        for z, upper in zip(LEVELS[1:4], LEVELS[2:5]):
            grille(p, x, x+.58, .151, z+.021, upper-.197, "frame", 47)
            p.box("reveal", x, x+.58, .14, .32, upper-.197, upper+.021)
        p.column("steel", (x+.13, .131, 4.31), (x+.13, .131, 16.442), .025, 8)
    p.box("coping", -.04, width+.04, -.149, 1.06, 16.43, 16.636, .026)
    p.box("reveal", -.04, width+.04, .918, 1.23, 16.63, 16.935)
    for j in range(6):
        u, v = j*width/6, (j+1)*width/6
        p.box("frame", u, u+.117, .82, 1.34, 16.63, 20.01)
        if j == 1:
            grille(p, u+.117, v, .84, 16.94, 19.95, "frame", 30)
        else:
            sash(p, u+.117, v, 1.12, 16.94, 19.95, 2)
    p.box("concrete", 0., width, -.125, 16.89, 20., 20.275)
    p.box("coping", 0., width, -.154, .092, 20.27, 20.50, .014)
    p.box("coping", 0., width, 16.7, 16.93, 20.27, 20.50, .014)
    # Short enclosing return between the tower and the recessed curtain.
    p.box("tile", 0., .28, 5.89, 16.86, .15, 20.)
    kit.place(group, "门厅 · 架空门廊与楼板", p, origin, EAST)
    kit.place(group, "门厅 · 三樘双开门", door_set, offset(origin, EAST, 3.071, 4.), EAST)
    kit.place(group, "门厅 · 九格玻璃幕墙", curtain(width-1.16, 9, 4.35, 16.426, 3,
              {(2, 2), (6, 2), (4, 6), (3, 10), (6, 10)}),
              offset(origin, EAST, .58), EAST)
    kit.place(group, "门厅 · 内院排窗", curtain(10.36, 8, .41, 19.98, 5,
              {(2, 6), (5, 14)}, "glass"), (-19.97, 21.46, 0.), WEST)
    for y in (9.86, 11.03, 18.96, 20.13):
        kit.place(group, "分体机 · 室外机", ac_unit, (-3.83, y, 16.636), EAST)
    for i, x in enumerate((-10.41, -7.73, -5.16)):
        obj = kit.place(group, "露台 · 抛物面天线", roof.dish, (x, 19.87, 20.275), .35+.07*i)
        obj.scale *= (.72, 1., .84)[i]


def signs(kit, group, lettering):
    def inscription(key, xyz, depth, mat, name):
        vertices, faces = lettering[key]
        p = Part()
        p.add(mat, [(u*.0001, -w*depth, v*.0001) for u, v, w in vertices], faces)
        kit.place(group, name, p, xyz, EAST)

    inscription("name", (-4.995, -6.62, 14.56), .091, "gold", "计算机楼 · 立体题字")
    inscription("plaque", (-6.976, 19.85, 1.925), .029, "bronze", "门廊 · 院牌")
    p = Part()
    p.box("stone", -.967, .967, -.316, .316, -.224, .183, .022)
    p.box("teal", -.75, .75, -.11, .11, .183, 4.79, .014)
    for x in (-.797, .797):
        p.box("gold", x-.05, x+.05, -.18, .18, .183, 4.89, .015)
    p.box("gold", -.75, .75, -.18, .18, 4.79, 4.89, .016)
    # Simplified architectural emblem, not a scan of the university seal.
    p.column("gold", (0., -.112, 4.038), (0., -.153, 4.038), .391, 64)
    p.column("white", (0., -.153, 4.038), (0., -.16, 4.038), .305, 64)
    p.ring("bronze", (0., -.153, 4.038), (0., 1., 0.), .375, .008, 64)
    p.ring("bronze", (0., -.16, 4.038), (0., 1., 0.), .306, .008, 52)
    p.ring("steel", (0., -.146, 4.038), (0., 1., 0.), .394, .006, 64)
    for x in (-.683, .683):
        for z in (.28, 4.724):
            p.column("bronze", (x, -.11, z), (x, -.12, z), .011, 8)
    for x in (-.176, .176):
        p.column("bronze", (x, -.153, 3.752), (x, -.16, 3.752), .011, 12)
    p.ring("gold", (0., -.063, 4.914), (0., 1., 0.), .051, .014, 24)
    for x in (-.69, .69):
        p.box("gold", x-.009, x+.009, -.117, -.11, .22, 4.76)
    for z in (3.505, .732):
        p.box("louver", -.659, .659, -.114, -.11, z, z+.009)
    tri = [(-.25, 4.169), (0., 3.774), (.25, 4.169)]
    p.add("teal", [(x, y, z) for y in (-.16, -.17) for x, z in tri],
          [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    for i, (x, z) in enumerate(tri):
        other, height = tri[(i+1) % 3]
        p.column("bronze", (x, -.17, z), (other, -.17, height), .01, 8)
    for z in (3.924, 4.082, 4.137):
        p.box("gold", -.116, .116, -.193, -.17, z, z+.019)
    for x in centers(-.116, .116, 5):
        p.box("gold", x-.009, x+.009, -.19, -.17, 3.943, 4.082)
    for x in (-.116, .116):
        p.column("gold", (0, -.183, 4.205), (x, -.183, 4.156), .013, 8)
    at = (9.55, 5.43, 0.)
    kit.place(group, "院系导视 · 铜框", p, at, EAST)
    inscription("rim", offset(at, EAST, 0., -.155, 4.038),
                .004, "dark", "院系导视 · 环字")
    inscription("crest", offset(at, EAST, 0., -.162, 4.038),
                .004, "dark", "院系导视 · 铭文")
    inscription("directory", offset(at, EAST, 0., -.126, 3.27),
                .032, "white", "院系导视 · 三列字")
    inscription("directory_en", offset(at, EAST, 0., -.113, 3.27),
                .006, "white", "院系导视 · 英文")
