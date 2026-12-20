"""Three perspectives of the same roof. Coordinates are local metres.
The 2D observations are approximate picks on the images cited in README, in
pixels from top left. They are fit constraints, not a third-party accuracy test.
"""
from math import cos, sin, hypot, sqrt

EAVE = 20.34
RISE = 3.86
SOUTH_HIP = (-64.45, -.355), (-14.44, -.355)
SOUTH_EAVE = (-70.46, -11.48), (-3.99, -11.48)
NORTH_EAVE = (1.84, 20.70), (1.84, 54.96)
LANTERN = 28.25
CAP = 3.51
OVERHANG = 1.50

# Image size, camera centre, heading left of north, pitch, roll (radians)
# and 36 mm sensor equivalent focal length. All values are estimates.
CAMERAS = {
    "实拍方向": ((1960, 1302), (91.642, -115.974, 1.903), .753013, .095684, -.012020, 55.770),
    "航拍方向": ((1080, 628), (37.193, -28.313, 39.834), .836316, -.419920, -.009479, 26.474),
    "街角": ((1002, 657), (36.746, -27.076, 1.534), .930304, .324175, .003396, 29.485),
}

POINTS = [
    ("南檐东角", (*SOUTH_EAVE[1], EAVE), (1022, 550), (287, 331), (286, 245)),
    ("南檐西角", (*SOUTH_EAVE[0], EAVE), (236, 653), (15, 147), (61, 439)),
    ("南翼脊东端", (*SOUTH_HIP[1], EAVE+RISE), (1014, 506), (349, 193), None),
    ("南翼脊西端", (*SOUTH_HIP[0], EAVE+RISE), (413, 592), (135, 112), None),
    ("南翼窗间带", (-5.04, -10.84, 16.718), (1010, 629), (294, 375), None),
    ("塔台东南角", (.27, -.27, 24.57), (1229, 475), (473, 227), (495, 209)),
    ("塔台西南角", (-9.27, -.27, 24.57), (1089, 495), (387, 205), (412, 259)),
    ("塔台东北角", (.27, 9.27, 24.57), (1344, 493), (577, 204), (610, 245)),
    ("塔檐东南角", (OVERHANG, -OVERHANG, LANTERN), (1228, 394), (468, 186), (489, 138)),
    ("塔檐西南角", (-9-OVERHANG, -OVERHANG, LANTERN), (1048, 425), (355, 149), (390, 212)),
    ("塔檐东北角", (OVERHANG, 9+OVERHANG, LANTERN), (1379, 424), (608, 151), (635, 196)),
    ("塔尖", (-4.5, 4.5, LANTERN+CAP), (1213, 353), (482, 94), None),
    ("北檐东南角", (*NORTH_EAVE[0], EAVE), (1505, 597), (704, 232), (751, 340)),
    ("北檐东北角", (*NORTH_EAVE[1], EAVE), (1816, 633), (902, 165), (972, 407)),
    ("北翼窗间带", (1.01, 21.46, 16.718), (1506, 656), (705, 272), (744, 389)),
    ("幕墙上角", (-3.11, 21.46, 16.43), (1435, 664), (661, 257), (702, 396)),
]


def project(point, camera):
    (w, h), centre, yaw, pitch, roll, lens = camera
    x, y, z = (a-b for a, b in zip(point, centre))
    horizontal = -x*sin(yaw) + y*cos(yaw)
    u = x*cos(yaw) + y*sin(yaw)
    v = horizontal*sin(pitch) - z*cos(pitch)
    depth = horizontal*cos(pitch) + z*sin(pitch)
    if depth <= 0:
        raise ValueError("point behind the camera")
    scale = lens*w/(36*depth)
    return (w/2 + scale*(u*cos(roll) - v*sin(roll)),
            h/2 + scale*(u*sin(roll) + v*cos(roll)))


def residuals(name):
    view = ("实拍方向", "航拍方向", "街角").index(name)
    errors = {}
    for label, point, *picks in POINTS:
        if picks[view] is None:
            continue
        x, y = project(point, CAMERAS[name])
        u, v = picks[view]
        errors[label] = hypot(x-u, y-v)
    return errors


if __name__ == "__main__":
    for name in CAMERAS:
        errors = residuals(name)
        rms = sqrt(sum(e*e for e in errors.values())/len(errors))
        print(f"{name}  RMS {rms:.2f} px  max {max(errors.values()):.2f} px")
