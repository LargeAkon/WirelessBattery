# -*- coding: utf-8 -*-
"""手柄：按品牌分文件，一个文件管这个品牌在这一类型下的全部型号。

`MODULES` 的顺序就是优先级。这里只放能给出确切百分比的手柄。
Xbox 无线的四档在 `providers/xinput.py`，不要在这个目录里再写一遍。
"""
from providers.packs.gamepad import betop, gamesir, haute, mojhon

MODULES = (
    gamesir,            # 3537 G7 Pro，心跳触发状态流
    betop,              # 20BC / 20DD 北通 T9、鲲鹏 20/70
    haute,              # 054C:0CE6 适配器形态 Haute42 4DS
    mojhon,             # E2B7:122C 墨将 烈风2 GALE2
)
