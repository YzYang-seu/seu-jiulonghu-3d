"""Materials specific to Jiulonghu's computer science complex. No photographic façades."""
from portico import material as m, kit
from campus.palette import rgb


def coordinates(anchor, angle):
    # Fixed courses continue through the returns, regardless of mesh instancing.
    xyz = m.node("NewGeometry").outputs["Position"]
    r = m.node("VectorRotate", rotation_type="Z_AXIS")
    m.feed(r.inputs["Vector"], m.vec("SUBTRACT", xyz, anchor))
    m.feed(r.inputs["Angle"], -angle)
    return r.outputs[0]


def veneer(key, name, color, anchor, angle):
    base = rgb(color)
    sh = m.shade(name, key, base, .56)
    xyz = coordinates(anchor, angle)
    sep = m.node("SeparateXYZ")
    m.feed(sep.inputs[0], xyz)
    uv = m.node("CombineXYZ")
    m.feed(uv.inputs[0], m.val("ADD", sep.outputs[0], sep.outputs[1]))
    m.feed(uv.inputs[1], sep.outputs[2])
    tile = m.node("TexBrick", offset=0.)
    m.feed(tile.inputs["Vector"], uv.outputs[0])
    for k, factor in (("Color1", .919), ("Color2", 1.067), ("Mortar", .48)):
        m.feed(tile.inputs[k], tuple(t*factor for t in base)+(1,))
    for k, value in (("Scale", 1.), ("Mortar Size", .0025), ("Mortar Smooth", .50),
                     ("Brick Width", .24), ("Row Height", .060)):
        m.feed(tile.inputs[k], value)
    fine = m.noise(xyz, 60., 2)
    stain = m.noise(m.vec("MULTIPLY", xyz, (1.8, 1.8, .18)), 1.65, 4)
    damp = m.remap(sep.outputs[2], -.08, 1.05, .67, 1.)
    # Fine runoff under the ledges and darker splashback near the base.
    z = sep.outputs[2]
    floor = m.val("FRACT", m.val("MULTIPLY", m.val("SUBTRACT", z, .32), 1/4.01))
    wash = m.noise(m.vec("MULTIPLY", xyz, (6.4, 6.4, .75)), 1., 4)
    trace = m.val("MULTIPLY", m.remap(wash, .483, .676, 0., .27),
                  m.remap(floor, .64, 1., .12, 1.))
    tone = m.val("MULTIPLY", m.remap(stain, .22, .74, .79, 1.08), damp)
    tone = m.val("MULTIPLY", tone, m.val("SUBTRACT", 1., trace))
    m.feed(sh.inputs[0], m.vec("SCALE", tile.outputs["Color"], tone))
    m.feed(sh.inputs["Roughness"], m.remap(fine, .25, .75, .44, .69))
    m.bump(m.val("MULTIPLY_ADD", tile.outputs["Fac"], -1., m.val("MULTIPLY", fine, .1)), .0021, .62)
    m.layout()


def windows(key, name, tint, reflect):
    # 12 mm closed panes. An analytical Fresnel reflection keeps shadows and
    # transmitted objects sharp through multiple real layers of glazing.
    m.shade(name, key, rgb(tint), .08)
    xyz = m.node("NewGeometry").outputs["Position"]
    clear = m.node("BsdfTransparent")
    m.feed(clear.inputs[0], (*rgb(tint), 1))
    wave = m.node("Bump")
    m.feed(wave.inputs["Height"], m.noise(xyz, 1.14, 2))
    m.feed(wave.inputs["Distance"], .006)
    m.feed(wave.inputs["Strength"], .56)
    coat = m.node("BsdfAnisotropic")
    m.feed(coat.inputs[0], (.79, .92, 1., 1.))
    m.feed(coat.inputs["Normal"], wave.outputs[0])
    m.feed(coat.inputs["Roughness"], m.remap(m.noise(xyz, 5.1, 2), .15, .83, .018, .052))
    # Through-rays continue straight through the parallel interfaces. Use a
    # two-sided Schlick fit so that an unbent ray on the inner face does not
    # encounter artificial total internal reflection.
    geo = m.node("NewGeometry")
    dot = m.node("VectorMath", operation="DOT_PRODUCT")
    m.feed(dot.inputs[0], geo.outputs["Incoming"])
    m.feed(dot.inputs[1], geo.outputs["True Normal"])
    facing = m.val("ABSOLUTE", dot.outputs["Value"])
    f0 = ((reflect-1.)/(reflect+1.))**2
    fr = m.val("MULTIPLY_ADD", m.val("POWER", m.val("SUBTRACT", 1., facing, clip=True), 5), 1.-f0, f0)
    ray = m.node("LightPath")
    shadow = m.val("MAXIMUM", ray.outputs["Is Shadow Ray"], ray.outputs["Is Diffuse Ray"])
    mix = m.node("MixShader")
    m.feed(mix.inputs[0], m.val("MULTIPLY", m.val("SUBTRACT", 1., shadow), fr))
    m.feed(mix.inputs[1], clear.outputs[0])
    m.feed(mix.inputs[2], coat.outputs[0])
    m.feed(m.out.inputs[0], mix.outputs[0])
    m.nt.nodes.remove(m.bs)
    m.layout()


def catalogue(anchor, angle, animate=False):
    kit.reset()
    veneer("tile", "浅米灰横条面砖 · 240 × 60", "c9c7c0", anchor, angle)
    veneer("plinth", "深灰面砖 · 勒脚", "676468", anchor, angle)
    windows("glass", "蓝灰中空窗", "e0e9e9", 1.75)
    windows("curtain", "门厅蓝绿镀膜玻璃", "d5e3e5", 2.18)
    windows("stair", "楼梯间低铁玻璃", "f4f8f6", 1.51)
    windows("clear", "入口透明玻璃", "eef6f6", 1.51)
    for key, name, color, rough, metal in [
            ("frame", "深蓝灰铝型材", "455464", .30, .59),
            ("louver", "百叶 · 暖灰氟碳漆", "a5a196", .42, .42),
            ("steel", "镀锌金属", "abaead", .34, .78),
            ("inox", "拉丝不锈钢", "cdd0cc", .23, .84),
            ("gold", "金属题字", "ecc069", .23, .81),
            ("bronze", "深色金属", "795224", .35, .73),
            ("teal", "导视 · 氟碳面漆", "347b7b", .43, .15)]:
        m.metal(key, name, rgb(color), rough, metal, .12 if key == "gold" else 0)
        if key == "teal":
            pos = m.node("TexCoord").outputs["Object"]
            rain = m.noise(m.vec("MULTIPLY", pos, (12., 12., 1.3)), 1.7, 4)
            patina = m.remap(rain, .232, .74, .64, 1.16)
            wear = m.remap(m.noise(pos, 3.9, 5), .18, .79, .71, 1.36)
            m.feed(m.bs.inputs[0], m.vec("SCALE", rgb(color), m.val("MULTIPLY", patina, wear)))
            m.layout()
    for key, name, color, rough in [
            ("coping", "檐口 · 浅色压顶", "e2dfd4", .49),
            ("reveal", "窗洞内衬", "a7a59e", .67),
            ("roof", "青灰瓦", "2d3644", .43),
            ("ridge", "脊瓦与收边", "394453", .41),
            ("stone", "粗面花岗岩", "96938e", .64),
            ("concrete", "露台混凝土", "898786", .85),
            ("dark", "遮光衬板", "232829", .86),
            ("rubber", "三元乙丙胶条", "181c20", .71),
            ("frost", "层间背板", "d2d6d4", .37),
            ("room", "室内墙面", "c3bdb0", .73),
            ("blind", "棉麻帘", "acaba0", .83),
            ("white", "白色粉末喷涂", "e0e0d9", .42),
            ("ac", "空调外壳", "bebcb2", .49)]:
        base = rgb(color)
        sh = m.shade(name, key, base, rough)
        if key in {"roof", "stone", "concrete", "coping", "ridge", "blind"}:
            p = m.node("NewGeometry").outputs["Position"]
            macro = m.noise(p, 1.1, 4)
            grain = m.noise(p, 108., 2)
            amount = m.val("MULTIPLY", m.remap(macro, .12, .87, .77, 1.17),
                           m.remap(grain, .25, .75, .88, 1.09))
            if key == "roof":
                # Actual overlapping courses carry the relief. Add cross joints
                # and the shallow roll on the face of each tile.
                xyz = coordinates(anchor, angle)
                sep = m.node("SeparateXYZ")
                m.feed(sep.inputs[0], xyz)
                normal = m.node("SeparateXYZ")
                m.feed(normal.inputs[0], m.node("NewGeometry").outputs["Normal"])
                use_y = m.val("GREATER_THAN", m.val("ABSOLUTE", normal.outputs[0]), .16)
                u = m.mix(sep.outputs[0], sep.outputs[1], use_y)
                phase = m.val("FRACT", m.val("MULTIPLY", u, 4.8))
                joint = m.val("LESS_THAN", phase, .036)
                crown = m.val("SINE", m.val("MULTIPLY", phase, 3.141593))
                grain = m.val("MULTIPLY_ADD", crown, .83, m.val("MULTIPLY", grain, .063))
                amount = m.val("MULTIPLY", amount, m.val("MULTIPLY_ADD", joint, -.54, 1.))
                m.feed(sh.inputs["Coat Weight"], .086)
                m.feed(sh.inputs["Coat Roughness"], .31)
            m.feed(sh.inputs[0], m.vec("SCALE", base, amount))
            m.bump(grain, {"stone": .0019, "roof": .014}.get(key, .00064), .52)
            m.layout()
    for key, col, evening in [("lamp", "ffdda8", 7.5), ("tube", "fff2d8", 3.9)]:
        s = m.shade("灯罩 · "+key, key, rgb(col), .4, 0, 1.23)
        strength = s.inputs["Emission Strength"]
        if not animate:
            continue
        strength.keyframe_insert("default_value", frame=1)
        strength.default_value = evening
        strength.keyframe_insert("default_value", frame=2)
    return kit.M
