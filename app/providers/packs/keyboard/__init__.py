# -*- coding: utf-8 -*-
"""键盘：按品牌分文件，一个文件管这个品牌在这一类型下的全部型号。"""
from providers.packs.keyboard import (
    ajazz, asus, atk, aula, cherry, eweadn, ganss, lingbao, mchose, rainy75, vgn,
)

MODULES = (
    rainy75,            # 36B0:3075 / 3071 Rainy75 V2，只读 OP 11
    aula,               # 3554:FA09 F99 Pro / 372E:106C HERO 68 Air
    cherry,             # 046A PIXIU75 块读
    ajazz,              # 3151:4011 黑爵 AK870
    lingbao,            # 3554:FA09 凌豹 K98
    eweadn,             # 0C45:FEFE 前行者 X87
    asus,               # 0B05:1ACE Scope II 96（要跨接口核对配对表）
    mchose,             # 3837 V1 键盘 / K7 / QHW 新代 dongle
    vgn,                # 320F:5088 V98 Pro
    atk,                # 373B VIA 通道
    ganss,              # 05AC:024F GS3104T-Pro / F108 Pro
)
