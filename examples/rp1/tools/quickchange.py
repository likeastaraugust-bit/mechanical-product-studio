from r42_common import (
    Unit,
    W,
    aqua,
    box,
    brass,
    cyl,
    ink,
    navy,
    orange,
    polar,
    rot,
    steel,
    tube,
    xy,
)


def mount(b, z, h, d=4.5):
    for x in (-15, 15):
        for y in (-9, 9):
            b = b.cut(cyl(d, h, x, y, z))
    return b


def arc_slot(r=21, w=5.6):
    h = w / 2
    a, b = r - h, r + h
    f = (
        W("XY", origin=(0, 0, -1))
        .moveTo(a, 0)
        .threePointArc(xy(a, 22.5), xy(a, 45))
        .lineTo(*xy(b, 45))
        .threePointArc(xy(b, 22.5), (b, 0))
        .close()
        .extrude(8)
    )
    return f.union(cyl(w, 8, r, 0, -1)).union(cyl(10.6, 8, *xy(r, 45), -1))


def changer():
    u = Unit(
        "Q3",
        "三点旋锁与停靠叉",
        "自研 I1 运动样机。缺少防倒转闭锁、承载验证、传感和电连接，禁止带载。",
    )
    tool = mount(cyl(68, 9, z=-9).intersect(box(60, 72, 9, z=-9)), -9, 9)
    tool = tool.union(cyl(19.98, 5.5)).cut(cyl(12, 18, z=-10))
    for x, y in polar(3, 21):
        tool = tool.cut(cyl(4, 9, x, y, -9))
    for x in (-15, 15):
        for y in (-9, 9):
            tool = tool.cut(cyl(8, 4.5, x, y, -4.5))
    u.put(
        "T01",
        "工具侧连接盘",
        tool,
        aqua,
        "7075-T6 表处后精修",
        "外圆 Ø68 对边60，厚9。止口 Ø19.98±0.005 高5.5。通线 Ø12，三销半径21。",
        (0, 0, -22),
        stage=3,
    )
    for j, (x, y) in enumerate([(a, b) for a in (-15, 15) for b in (-9, 9)]):
        u.put(
            "V0" + str(j),
            "工具盘紧固件包络",
            cyl(3.2, 12, x, y, -16.5).union(cyl(7, 4, x, y, -4.5)),
            ink,
            "M4 候选",
            "沿 −Z 安装，示芯径。名义旋合 7.5，须复核孔底和螺纹。",
            (x, y, 26),
            None,
            "候选",
            False,
            2,
        )
    for j, (x, y) in enumerate(polar(3, 21)):
        pin = (
            cyl(3.98, 8, x, y, -8)
            .union(cyl(5, 6.25, x, y, 0))
            .union(cyl(9.6, 3, x, y, 6.25))
        )
        u.put(
            "T1" + str(j),
            "锁销",
            pin,
            brass,
            "40Cr 调质后磨削",
            "Ø5颈长6.25，头 Ø9.6×3。尾 Ø3.98×8，连接防松方式待核。",
            (x * 0.65, y * 0.65, 17),
            stage=3,
        )
    master = tube(66, 20.08, 6)
    slot = arc_slot()
    for k in range(3):
        master = master.cut(rot(slot, 120 * k))
    for a in (60, 180, 300):
        x, y = xy(28, a)
        master = master.cut(cyl(3.3, 6, x, y))
    u.put(
        "A01",
        "腕侧槽盘",
        master,
        navy,
        "40Cr 预硬，试磨",
        "Ø66×6。弧槽中径42，宽5.6，行程45°，入口 Ø10.6。中心孔 Ø20.08±0.01。",
        (0, 0, 26),
        stage=2,
    )
    cap = tube(66, 16, 6, z=11)
    for x in (-21, 21):
        cap = cap.cut(cyl(3.4, 6, x, 0, 11))
    for j, (x, y) in enumerate(polar(3, 28, 60)):
        cap = cap.cut(cyl(4.5, 6, x, y, 11))
        u.put(
            "A1" + str(j),
            "支承套",
            tube(8, 4.5, 5, x, y, 6),
            steel,
            "不锈钢",
            "Ø8 / Ø4.5 ×5。三件同组等长。",
            (0, 0, 34),
            stage=2,
        )
        u.put(
            "A2" + str(j),
            "连接螺钉包络",
            cyl(3.2, 16, x, y, 1).union(cyl(7, 4, x, y, 17)),
            ink,
            "M4 候选",
            "轴线按 3×120° PCD56，螺纹仅示芯径。",
            (0, 0, 58),
            None,
            "候选",
            False,
            1,
        )
    u.put(
        "A02",
        "腕侧盖板",
        cap,
        steel,
        "7075-T6",
        "X ±21 双 Ø3.4 取自 YCL.M000331 孔距。定位、有效旋合与腕壳空间待测。",
        (0, 0, 44),
        stage=1,
    )
    # Stops are flat faces on the outer rails. Open end at negative Y.
    rack = box(84, 12, 12, 0, 53, -14).union(box(14, 14, 5, 0, 41.2, -9))
    for i in (-1, 1):
        rack = rack.union(box(17, 99, 5, i * 33.5, -2.5, -14)).union(
            box(11.7, 99, 6, i * 36.15, -2.5, -9)
        )
        rack = rack.cut(cyl(5.5, 12, i * 33.5, 53, -14))
    u.put(
        "D01",
        "停靠叉",
        rack,
        orange,
        "6061-T6 试制",
        "向 −Y 开口。内口 50，止转对边60.6，导轨下表面 Z−14。安装 2×Ø5.5。",
        (0, 0, 0),
        stage=0,
    )
    u.dump(dict(lock_deg=45, exit_lift=26, dock_approach="-Y", retention="unverified"))
    return u
