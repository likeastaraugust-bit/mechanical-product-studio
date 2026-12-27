# RP1 · 双臂精密插轴工位 I1

改进版试制设计。公差和工艺为设计建议，实物未验。

三件实体已读回。对轴向拆装 41 个位置的三组实体逐对布尔求交，均未超过 0.000001 mm³。只检查同轴、标称、刚性工件，不含夹爪和机器人。直径差 0.022 至 0.058 mm，沉座直径差 0.032 至 0.068 mm，轴端最小余量 2.96 mm。建议公差依据首轮几何误差分配，未计倾角、圆度、夹紧变形及热膨胀。打印练习版独立调整三处尺寸，禁止和 I1 混用。

~~~json
[
  {
    "solid_count": 3,
    "volumes_mm3": {
      "ST01": 65206.445382093014,
      "ST02": 9476.991649551195,
      "ST03": 6871.075415076426
    }
  },
  "STEP volume and solid count",
  {
    "id": "ST01",
    "linear_dimensions_mm": [
      90.0,
      64.0,
      12.0
    ],
    "cylinders": 5,
    "scale": 1,
    "sheet": "reference only"
  },
  {
    "id": "ST02",
    "linear_dimensions_mm": [
      24.0,
      24.0,
      28.0
    ],
    "cylinders": 1,
    "scale": 2,
    "sheet": "reference only"
  },
  {
    "id": "ST03",
    "linear_dimensions_mm": [
      18.0,
      18.0,
      41.00000000000023
    ],
    "cylinders": 0,
    "scale": 1.5,
    "sheet": "reference only"
  },
  {
    "viewer": "interactive.html",
    "steps": 2,
    "offline": true,
    "positions_and_links": 3,
    "video_frames": 144
  },
  {
    "viewer": "autoplay.html",
    "steps": 2,
    "offline": true,
    "positions_and_links": 3,
    "video_frames": 0
  }
]
~~~
