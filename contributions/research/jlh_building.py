"""Computer Science complex. Local y=0 is the south-east corner of the stair tower."""
from jlh_parts import Part, SOUTH, EAST, NORTH, WEST
from jlh_facade import facades, ac_unit, drain, LEVELS, sash
from jlh_entry import curtain, lobby, signs, stairs, tower
import jlh_roof as roof


def floors(kit, group, name, sections, partitions):
    """Set the soffits back from the open windows. The interior is for sight lines."""
    p = Part()
    for i, z in enumerate(LEVELS):
        for x0, x1, y0, y1 in sections:
            p.box("room" if i else "concrete", x0, x1, y0, y1, z-.24, z)
        if i == len(LEVELS)-1:
            continue
        for x0, x1, y0, y1 in partitions:
            p.box("room", x0, x1, y0, y1, z, LEVELS[i+1]-.24)
    kit.place(group, name, p)


def north(kit, group):
    # The south-facing return and the long east gallery meet at the glazed lobby.
    facades(kit, group, [
        ("北翼 · 东端", (1.01, 21.46), (1.01, 54.15), EAST,
           [(1.17, 3.89, 1, True), (4.88, 27.38, 6, False), (28.25, 31.12, 1, True)]),
        ("北翼 · 门前返墙", (-3.11, 21.46), (1.01, 21.46), SOUTH, []),
        ("北翼 · 东北转折", (1.01, 54.15), (-4.08, 54.15), NORTH,
           [(1.04, 4.04, 1, True)]),
        ("北翼 · 端部短窗", (-4.08, 54.15), (-4.08, 57.64), EAST,
           [(.37, 3.12, 1, True)]),
        ("北翼 · 临三江西路", (-4.08, 57.64), (-64.62, 57.64), NORTH,
           [(1.42, 5.17, 1, True), (6.14, 54.89, 13, False), (55.82, 59.57, 1, True)]),
        ("北翼 · 西山墙", (-64.62, 57.64), (-64.62, 49.46), WEST,
           [(2.14, 5.89, 1, True)]),
        ("北翼 · 西阶转折", (-64.62, 49.46), (-69.09, 49.46), NORTH,
           [(.6, 3.86, 1, True)]),
        ("北翼 · 实验室西窗", (-69.09, 49.46), (-69.09, 35.27), WEST,
           [(1.38, 12.63, 3, False)]),
        ("北翼 · 内院向阳面", (-69.09, 35.27), (-20.03, 35.27), SOUTH,
           [(1.52, 4.52, 1, True), (5.72, 43.22, 10, False), (44.5, 47.5, 1, True)]),
        ("北翼 · 内院折返", (-20.03, 35.27), (-20.03, 21.46), WEST,
           [(1.27, 12.52, 3, False, 2)]),
    ])
    floors(kit, group, "北翼 · 进深与楼板",
           [(-68.62, -19.52, 35.78, 49.),
            (-19.52, -3.11, 21.46, 21.94), (-19.52, .49, 21.94, 49.), (-64.14, .49, 49., 53.66),
            (-64.14, -4.56, 53.66, 57.15)],
           [(-68.59, -6.1, 43.03, 43.24), (-64., -5., 48.25, 48.46),
            (-12.36, -12.13, 21.46, 42.87), (-8.75, -8.51, 21.46, 42.87)])
    for x, y, angle in [(-10.01, 57.64, NORTH), (-59.57, 57.64, NORTH),
                        (-25.35, 35.27, SOUTH), (1.01, 49.29, EAST)]:
        kit.place(group, "落水管 · 环箍", drain, (x, y, 0), angle)
    for x in (-55.87, -44.62, -33.37):
        for z in (6.84, 10.85, 14.86):
            kit.place(group, "分体机 · 室外机", ac_unit, (x, 35.27, z), SOUTH)
    roof.north(kit, group)


def corner(kit, group):
    # Glazed secondary stair at the south-west end, set back by two metres.
    # The end return is 560 mm thick. Start on its inside edge to keep the
    # western pier continuous, including the dark band at ground level.
    kit.place(group, "南翼 · 西楼梯间", curtain(4.65, 3, .24, 16.57, 4, {(1, 10)}),
              (-69.11, -10.84, 0), SOUTH)
    kit.place(group, "南翼 · 西梯折角", curtain(2.24, 2, .24, 16.57, 4),
              (-64.46, -10.84, 0), EAST)
    kit.place(group, "南翼 · 内凹采光", curtain(7.54, 5, .24, 16.57, 4, {(1, 6), (3, 14)}),
              (-64.46, -8.60, 0), SOUTH)
    p = Part()
    p.box("plinth", -69.11, -64.46, -10.84, -10.36, -.27, .24)
    p.box("plinth", -64.71, -64.46, -10.36, -8.6, -.27, .24)
    p.box("plinth", -64.46, -56.92, -8.6, -8.1, -.27, .24)
    p.box("reveal", -69.11, -56.92, -10.91, -8.06, 16.57, 16.91)
    p.box("tile", -64.70, -64.40, -10.84, -8.24, 16.91, 20.02)
    p.box("tile", -57.30, -56.92, -10.84, -8.24, 16.91, 20.02)
    sash(p, -69.11, -64.70, -10.4, 16.959, 19.79)
    sash(p, -64.4, -57.3, -8.51, 16.959, 19.79, 5)
    p.box("plinth", -56.92, -56.52, -10.28, -8.13, -.27, LEVELS[1])
    p.box("tile", -56.92, -56.52, -10.28, -8.13, LEVELS[1], 20.)
    for z in LEVELS[1:]:
        p.box("tube", -67.5, -66.36, -8., -7.7, z-.324, z-.24)
    kit.place(group, "南翼 · 西梯平台", p)
    stair = kit.place(group, "南翼 · 西梯楼梯及栏杆", lambda: stairs(False), (-56.96, -8.4, 0))
    stair.scale = (.78, .56, 1.)


def south(kit, group):
    corner(kit, group)
    facades(kit, group, [
        ("南翼 · 南窗列", (-56.92, -10.84), (-5.04, -10.84), SOUTH,
           [(1.31, 4.16, 1, False), (5.09, 42.59, 10, False),
            (43.25, 46.1, 1, False), (47.67, 51.42, 1, True)]),
        ("南翼 · 题字山墙", (-5.04, -10.84), (-5.04, 0.), EAST,
           [(7.43, 10.29, 1, True)]),
        ("南翼 · 西端窗", (-69.67, -7.46), (-69.67, -10.84), WEST, []),
        ("南翼 · 西侧短墙", (-74.15, -7.46), (-69.67, -7.46), SOUTH,
           [(.7, 3.7, 1, True)]),
        ("南翼 · 西侧实验室", (-74.15, 18.65), (-74.15, -7.46), WEST,
           [(1.69, 24.19, 6, False)]),
        ("南翼 · 西北窗", (-53.51, 18.65), (-74.15, 18.65), NORTH,
           [(.92, 19.67, 5, False)]),
        ("南翼 · 内院西端", (-53.51, 11.11), (-53.51, 18.65), EAST,
           [(.82, 6.52, 2, True)]),
        ("南翼 · 庭院排窗", (-19.97, 11.11), (-53.51, 11.11), NORTH,
           [(1.77, 31.77, 8, False)]),
    ])
    floors(kit, group, "南翼 · 房间分隔与楼板",
           [(-69.11, -64.83, -10.4, -6.98), (-64.83, -63.71, -8.12, -6.98),
            (-57.17, -56.52, -8.12, -6.98), (-56.52, -5.49, -10.35, -6.98),
            (-73.69, -63.71, -6.98, -3.57), (-57.17, -5.49, -6.98, -3.57),
            (-73.69, -5.49, -3.57, 0.),
            (-73.69, -9., 0, 9.), (-73.69, -19.97, 9., 10.62),
            (-73.69, -53.99, 10.62, 18.19)],
           [(-73.46, -5.59, -3.36, -3.14), (-73.46, -9.01, 3.17, 3.41),
            (-65.26, -65.04, 3.42, 17.88), (-62.73, -62.51, 3.42, 17.88)])
    for x, y, angle in [(-56.3, -10.84, SOUTH), (-69.67, -8.9, WEST),
                        (-53.51, 17.91, EAST), (-20.7, 11.11, NORTH)]:
        kit.place(group, "落水管 · 环箍", drain, (x, y, 0.), angle)
    for z in (6.94, 10.95, 14.96):
        kit.place(group, "分体机 · 室外机", ac_unit, (-10., -10.84, z))
    roof.south(kit, group)


def architecture(kit, lettering):
    from jlh_checks import structure
    building = kit.group("科研区 · 计算机楼")
    building["anchor_xyz"] = kit.anchor
    building["yaw_rad"] = kit.angle
    building["osm_ways"] = "299961623 / 299961609"
    north(kit, kit.group("北翼 · 299961623", building))
    south(kit, kit.group("南翼 · 299961609", building))
    entry = kit.group("共用东入口 · 角塔与门厅", building)
    tower(kit, entry)
    lobby(kit, entry)
    signs(kit, entry, lettering)
    structure(kit, building)
